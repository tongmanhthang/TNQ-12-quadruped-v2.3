"""Môi trường Gymnasium cho TNQ-12 trên MuJoCo.

Hai chế độ điều khiển (tham số `mode`):
  "residual" (mặc định, hội tụ nhanh trên CPU): dáng đi trot giải tích tạo vị trí bàn chân,
      chính sách (policy) chỉ học phần HIỆU CHỈNH nhỏ ±FOOT_RESIDUAL cho mỗi bàn chân.
      Hành động bằng 0 = dáng đi gốc. Cách này lấy từ Leika (simulation/src/envs/quadruped_mj_env.py).
  "joint": chính sách xuất trực tiếp độ lệch 12 góc khớp quanh tư thế đứng (RL thuần,
      cần nhiều bước huấn luyện hơn; dùng để so sánh trong bài báo).

Quan sát (35 chiều) - chỉ dùng thứ phần cứng thật có (servo RC không có encoder):
  gravity trong hệ thân (3) + gyro (3) + lệnh khớp trước (12) + đồng hồ pha sin/cos (2)
  + lệnh vận tốc (3) + hành động trước (12).
Vận tốc thân, độ cao thân chỉ dùng để TÍNH THƯỞNG (mô phỏng biết, robot thật không biết).

Ngẫu nhiên hoá miền (domain randomization) - phục vụ đề tài NCKH số 2:
  mass_range   : nhân khối lượng các khâu
  friction_range: hệ số ma sát bàn chân
  payload_range: tải (kg) gắn lên lưng, lệch tâm ngẫu nhiên
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import gymnasium as gym
import mujoco
import numpy as np

from .config import CFG, joint_limits
from .gait import GaitParams, TrotGait
from .kinematics import feet_to_joints, stand_pose
from .servo_model import ServoTorqueSpeed

SCENE = Path(__file__).resolve().parents[1] / "models" / "scene.xml"
CONTROL_DT = 0.02            # 50 Hz = tần số xung PWM của servo RC / PCA9685
FOOT_RESIDUAL = 0.03         # m, biên độ hiệu chỉnh tối đa mỗi trục bàn chân
JOINT_RESIDUAL = 0.5         # rad, chế độ "joint"


@dataclass
class EnvConfig:
    mode: str = "residual"
    episode_s: float = 20.0
    vx_range: tuple = (0.0, 0.15)    # m/s - lệnh tiến (D-040: servo chỉ đủ ≤ 0.15 m/s, D-035)
    vy_range: tuple = (0.0, 0.0)     # m/s - đặt khác 0 để học đi ngang
    yaw_range: tuple = (0.0, 0.0)    # rad/s - đặt khác 0 để học quay
    resample_s: float = 5.0          # đổi lệnh mỗi 5 s
    # ---- domain randomization (None = tắt) ----
    mass_range: tuple | None = None       # vd (0.8, 1.2)
    friction_range: tuple | None = None   # vd (0.4, 1.2)
    payload_range: tuple | None = None    # vd (0.0, 1.0) kg
    push: bool = False                    # đẩy ngẫu nhiên vào thân
    obs_noise: float = 0.0                # nhiễu IMU (độ lệch chuẩn)
    latency_steps: int = 0                # trễ lệnh tối đa (số chu kỳ 20 ms)
    servo_speed_limit: bool = True        # giới hạn mô-men theo tốc độ servo (robotdog/servo_model.py, D-035)
    # ---- phiên bản phần thưởng (D-042) ----
    # 1: r_vel = 2·exp(-|v_xy - cmd|² / 0.004) trên vận tốc TỨC THỜI (bản gốc, mọi lần chạy trước 11/12 17:00)
    # 2: r_vel = 2·exp(-|v̄_xy - cmd|² / 0.0056) trên vận tốc TRUNG BÌNH TRƯỢT 1 chu kỳ dáng đi (33 bước = 0.66 s)
    reward_version: int = 1
    # ---- mô hình (D-060, 16/12) ----
    # "scene.xml" = bản tương đương (servo gối đặt tại khớp gối, tỉ lệ 1:1);
    # "scene_linkage.xml" = bản vòng kín (servo gối trên đùi + tay quay + thanh đẩy, khép vòng bằng equality)
    #   mặc định lấy từ biến môi trường TNQ_SCENE (để evaluate.py chạy nhiều tiến trình dùng chung), không có thì scene.xml
    scene: str = field(default_factory=lambda: os.environ.get("TNQ_SCENE", "scene.xml"))


def quat_rotate_inv(q, v):
    out = np.zeros(3)
    mujoco.mju_rotVecQuat(out, np.asarray(v, float), np.array([q[0], -q[1], -q[2], -q[3]]))
    return out


class TNQ12Env(gym.Env):
    metadata = {"render_modes": ["rgb_array"], "render_fps": int(1 / CONTROL_DT)}

    def __init__(self, ecfg: EnvConfig = EnvConfig(), render_mode=None, seed=None):
        super().__init__()
        self.ec = ecfg
        self.model = mujoco.MjModel.from_xml_path(str(SCENE.parent / self.ec.scene))
        self.data = mujoco.MjData(self.model)
        self.n_sub = int(round(CONTROL_DT / self.model.opt.timestep))
        self.servo_ts = ServoTorqueSpeed(self.model, CFG, enabled=self.ec.servo_speed_limit)
        self.gait = TrotGait(GaitParams())
        self.q_stand = stand_pose()
        self.floor_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
        lim = np.array([[*joint_limits("abad", l), *joint_limits("hip", l), *joint_limits("knee", l)] for l in CFG.leg_names])
        self.q_lo, self.q_hi = lim[:, 0::2].reshape(-1), lim[:, 1::2].reshape(-1)  # thứ tự FL,FR,RL,RR x (abad,hip,knee)
        self.render_mode = render_mode
        self._renderer = None
        self.np_rng = np.random.default_rng(seed)

        m = self.model
        self.base_id = m.body("base").id
        self.foot_geoms = [m.geom(f"{l}_foot").id for l in CFG.leg_names]
        # địa chỉ qpos/qvel của 12 khớp chân (FL,FR,RL,RR x abad,hip,knee) — đúng cho cả bản vòng kín (có thêm khớp phụ)
        jn = [f"{l}_{j}" for l in CFG.leg_names for j in ("abad", "hip", "knee")]
        self.leg_qadr = np.array([m.jnt_qposadr[m.joint(n).id] for n in jn])
        self.leg_vadr = np.array([m.jnt_dofadr[m.joint(n).id] for n in jn])
        self.nom_mass = m.body_mass.copy()
        self.nom_ipos = m.body_ipos.copy()
        self.nom_fric = m.geom_friction.copy()
        self.nom_inertia = m.body_inertia.copy()

        self.action_space = gym.spaces.Box(-1, 1, (12,), np.float32)
        self.observation_space = gym.spaces.Box(-np.inf, np.inf, (35,), np.float32)
        self.max_steps = int(self.ec.episode_s / CONTROL_DT)
        self.cmd = np.zeros(3)
        self.fixed_cmd = None      # gán [vx, vy, wz] để cố định lệnh khi đánh giá
        self.latency = 0

    # ------------------------------------------------------------ randomization
    def _randomize(self):
        m, r, e = self.model, self.np_rng, self.ec
        m.body_mass[:] = self.nom_mass
        m.body_ipos[:] = self.nom_ipos
        m.body_inertia[:] = self.nom_inertia
        m.geom_friction[:] = self.nom_fric
        if e.mass_range:
            k = r.uniform(*e.mass_range, size=m.nbody)
            m.body_mass[:] = self.nom_mass * k
            m.body_inertia[:] = self.nom_inertia * k[:, None]
        if e.payload_range:
            p = r.uniform(*e.payload_range)
            mb = m.body_mass[self.base_id]
            off = np.array([r.uniform(-0.05, 0.05), r.uniform(-0.03, 0.03), 0.04])
            m.body_ipos[self.base_id] = (mb * self.nom_ipos[self.base_id] + p * off) / (mb + p)
            m.body_mass[self.base_id] = mb + p
        if e.friction_range:
            # MuJoCo lấy ma sát tiếp xúc = MAX của 2 geom (cùng priority). Nền có ma sát 1.0 nên nếu chỉ
            # đổi ma sát chân thì mọi mu < 1.0 vô tác dụng (lỗi phát hiện 11/12/2026, D-041) -> đặt cả nền = mu.
            mu = r.uniform(*e.friction_range)
            for g in self.foot_geoms:
                m.geom_friction[g, 0] = mu
            m.geom_friction[self.floor_id, 0] = mu
        mujoco.mj_setConst(m, self.data)
        self.latency = int(r.integers(0, e.latency_steps + 1)) if e.latency_steps else 0

    # ------------------------------------------------------------ gym API
    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self.np_rng = np.random.default_rng(seed)
        self._randomize()
        mujoco.mj_resetDataKeyframe(self.model, self.data, 0)
        mujoco.mj_forward(self.model, self.data)
        self.gait.reset()
        self.gait.phase = float(self.np_rng.uniform(0, 1))
        self.prev_action = np.zeros(12)
        self.prev_q_cmd = self.q_stand.copy()
        self.cmd_buf = [self.q_stand.copy()] * 4
        self.t = 0
        self.v_hist = []                      # vận tốc thân xy các chu kỳ điều khiển gần nhất (reward v2)
        self._sample_cmd()
        return self._obs(), {}

    def _sample_cmd(self):
        e, r = self.ec, self.np_rng
        if self.fixed_cmd is not None:
            self.cmd = np.array(self.fixed_cmd, float)
        else:
            self.cmd = np.array([r.uniform(*e.vx_range), r.uniform(*e.vy_range), r.uniform(*e.yaw_range)])

    def action_to_joints(self, a):
        if self.ec.mode == "residual":
            feet = self.gait.step(CONTROL_DT, self.cmd) + a.reshape(4, 3) * FOOT_RESIDUAL
            q, _ = feet_to_joints(feet)
            return q
        self.gait.step(CONTROL_DT, self.cmd)  # chỉ dùng làm đồng hồ pha
        return np.clip(self.q_stand + a * JOINT_RESIDUAL, self.q_lo, self.q_hi)

    def step(self, action):
        a = np.clip(np.asarray(action, float), -1, 1)
        q_cmd = self.action_to_joints(a)
        self.cmd_buf = self.cmd_buf[1:] + [q_cmd]
        self.data.ctrl[:] = self.cmd_buf[-1 - self.latency]
        if self.ec.push and self.np_rng.random() < 0.004:
            self.data.xfrc_applied[self.base_id, :2] = self.np_rng.uniform(-15, 15, 2)
        sat_n = 0
        for _ in range(self.n_sub):
            self.servo_ts.apply(self.model, self.data)
            mujoco.mj_step(self.model, self.data)
            sat_n += bool(np.any(self.saturated(frac=0.995)))
        self.data.xfrc_applied[self.base_id] = 0
        self.t += 1
        if self.ec.resample_s and self.t % int(self.ec.resample_s / CONTROL_DT) == 0:
            self._sample_cmd()
        rew, terms, done = self._reward(a)
        terms["sat_frac"] = sat_n / self.n_sub          # tỉ lệ bước con (2 ms) có khớp chạm giới hạn mô-men
        self.prev_action, self.prev_q_cmd = a, q_cmd
        trunc = self.t >= self.max_steps
        return self._obs(), rew, done, trunc, terms

    # ------------------------------------------------------------ obs / reward
    def base_state(self):
        d = self.data
        q = d.qpos[3:7].copy()
        v_body = quat_rotate_inv(q, d.qvel[0:3])
        w_body = d.qvel[3:6].copy()        # MuJoCo: vận tốc góc free joint đã ở hệ thân
        grav = quat_rotate_inv(q, [0, 0, -1])
        return q, v_body, w_body, grav, d.qpos[2]

    def _obs(self):
        _, _, w, g, _ = self.base_state()
        if self.ec.obs_noise:
            w = w + self.np_rng.normal(0, self.ec.obs_noise * 5, 3)
            g = g + self.np_rng.normal(0, self.ec.obs_noise, 3)
        ph = 2 * np.pi * self.gait.phase
        return np.concatenate([g, w, self.prev_q_cmd - self.q_stand, [np.sin(ph), np.cos(ph)],
                               self.cmd, self.prev_action]).astype(np.float32)

    def _reward(self, a):
        _, v, w, g, z = self.base_state()
        tau = self.data.actuator_force
        h0 = CFG.stand_height + CFG.foot_radius
        if self.ec.reward_version == 2:
            # trung bình trượt theo 1 chu kỳ trot (1/freq = 0.667 s ≈ 33 bước 20 ms): bỏ dao động vận tốc trong nhịp
            n_win = max(1, int(round(1.0 / (self.gait.p.freq * CONTROL_DT))))
            self.v_hist = (self.v_hist + [v[:2].copy()])[-n_win:]
            vf = np.mean(self.v_hist, axis=0)
            r_vel = 2.0 * np.exp(-((vf[0] - self.cmd[0]) ** 2 + (vf[1] - self.cmd[1]) ** 2) / 0.0056)
        elif self.ec.reward_version == 3:
            return self._reward_leika(a, v, w, g, z, tau, h0)
        else:
            r_vel = 2.0 * np.exp(-((v[0] - self.cmd[0]) ** 2 + (v[1] - self.cmd[1]) ** 2) / 0.004)
        terms = {
            "r_vel": r_vel,
            "r_yaw": 1.0 * np.exp(-((w[2] - self.cmd[2]) ** 2) / 0.02),   # giữ hướng: đi thẳng không bị xoay
            "p_upright": -2.0 * (g[0] ** 2 + g[1] ** 2),
            "p_height": -30.0 * (z - h0) ** 2,
            "p_vz": -1.0 * v[2] ** 2,
            "p_angvel": -0.05 * (w[0] ** 2 + w[1] ** 2),
            "p_torque": -0.02 * np.sum(tau ** 2),
            "p_sat": -1.0 * np.mean(self.saturated(tau)),  # servo chạm giới hạn (theo giới hạn mô-men–tốc độ hiện tại)
            "p_arate": -0.02 * np.sum((a - self.prev_action) ** 2),
            "p_action": -0.02 * np.sum(a ** 2),
            "p_selfcol": -1.0 * float(self.self_contacts() > 0),   # chân chạm chân / chân chạm thân (CAD v2.1 §4)
            "alive": 0.2,
        }
        rew = float(sum(terms.values()))
        done = bool(g[2] > -0.6 or z < 0.09)
        if done:
            rew -= 5.0
        terms.update(vx=v[0], vy=v[1], wz=w[2], cmd_vx=self.cmd[0], z=z,
                     tau_max=float(np.max(np.abs(tau))))
        return rew, terms, done

    def _reward_leika(self, a, v, w, g, z, tau, h0):
        """Phần thưởng 3 = hàm thưởng GỐC của ví dụ Leika (simulation/src/envs/quadruped_mj_env.py,
        _reward_and_done), giữ nguyên hệ số; chỉ thay đại lượng của robot Leika bằng của TNQ-12
        (độ cao đứng h0, hình bàn chân). Điều kiện ngã giữ như TNQ-12 để tiêu chí đánh giá không đổi;
        phạt ngã −1 như Leika. Dùng cho thí nghiệm B2 (17/12): chứng minh việc chỉnh hàm thưởng."""
        d = self.data
        slip = 0.0
        res = np.zeros(6)
        on = set()
        for i in range(d.ncon):
            c = d.contact[i]
            for k, fg in enumerate(self.foot_geoms):
                if (c.geom1 == fg and c.geom2 == self.floor_id) or (c.geom2 == fg and c.geom1 == self.floor_id):
                    on.add(k)
        for k in on:
            mujoco.mj_objectVelocity(self.model, d, mujoco.mjtObj.mjOBJ_GEOM, self.foot_geoms[k], res, 0)
            slip += res[3] ** 2 + res[4] ** 2
        terms = {
            "r_vel": 3.0 * np.exp(-((v[0] - self.cmd[0]) ** 2 + (v[1] - self.cmd[1]) ** 2) / 0.0025),
            "r_yaw": 1.0 * np.exp(-((w[2] - self.cmd[2]) ** 2) / 0.15),
            "p_upright": -1.0 * (g[0] ** 2 + g[1] ** 2),
            "p_height": -20.0 * (z - h0) ** 2,
            "p_vz": -0.5 * v[2] ** 2,
            "p_energy": -5e-3 * np.sum(tau ** 2),
            "p_power": -2e-3 * float(np.sum(np.abs(tau * d.actuator_velocity))),
            "p_arate": -0.01 * np.sum((a - self.prev_action) ** 2),
            "p_slip": -0.02 * slip,
            "p_angvel": -0.01 * (w[0] ** 2 + w[1] ** 2),
            "p_res": -0.02 * np.sum(a ** 2),
            "alive": 0.1,
        }
        rew = float(sum(terms.values()))
        done = bool(g[2] > -0.6 or z < 0.09)
        if done:
            rew -= 1.0
        terms.update(vx=v[0], vy=v[1], wz=w[2], cmd_vx=self.cmd[0], z=z,
                     tau_max=float(np.max(np.abs(tau))))
        return rew, terms, done

    def saturated(self, tau=None, frac=0.98):
        """Mảng bool: khớp nào đang chạm giới hạn mô-men (đã tính giới hạn theo tốc độ nếu bật)."""
        tau = self.data.actuator_force if tau is None else tau
        fr = self.model.actuator_forcerange
        return (np.abs(tau) > 1e-3) & np.where(tau >= 0, tau >= frac * fr[:, 1], tau <= frac * fr[:, 0])

    def self_contacts(self) -> int:
        """Số tiếp xúc giữa 2 hình va chạm của chính robot (không tính sàn)."""
        d, n = self.data, 0
        for i in range(d.ncon):
            c = d.contact[i]
            if c.geom1 != self.floor_id and c.geom2 != self.floor_id:
                n += 1
        return n

    def render(self):
        if self._renderer is None:
            self._renderer = mujoco.Renderer(self.model, 480, 640)
            self._cam = mujoco.MjvCamera()
            self._cam.type = mujoco.mjtCamera.mjCAMERA_TRACKING
            self._cam.trackbodyid = self.base_id
            self._cam.distance, self._cam.azimuth, self._cam.elevation = 0.9, 135, -20
        self._renderer.update_scene(self.data, self._cam)
        return self._renderer.render()

    def close(self):
        if self._renderer is not None:
            self._renderer.close()
            self._renderer = None
