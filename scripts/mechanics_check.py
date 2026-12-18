"""Tải cơ cấu từ mô phỏng MuJoCo - phục vụ đánh giá kỹ thuật CAD (KHÔNG phải huấn luyện).

Bộ chạy GIỐNG môi trường RL (robotdog/env.py): lệnh khớp cập nhật 50 Hz (giữ 20 ms), servo vị trí kp trong MJCF,
**giới hạn mô-men theo tốc độ** (robotdog/servo_model.py: min(0.75 tau_kẹt, tau_kẹt (1 - |w|/w0)) khi kéo).
Bộ điều khiển: IK + dáng đi/tư thế mở, KHÔNG có RL.

Kịch bản
  S1 dung_yen       : đứng yên 3 s
  S2 trot_0.10 / S3 trot_0.15 / S4 trot_0.20 : trot nền, 6 s (bỏ 1 s đầu)
  S5 dung_day       : ngồi xuống thấp nhất (bàn chân cách hip 0.13 m) trong 1 s rồi đứng lên 0.205 m trong 1 s
  S6 dung_3_chan    : dời thân 30 % về tam giác FR-RL-RR trong 1.5 s, nhấc FL 30 mm, giữ 2 s
  S7 trot_0.10_tai_0.3kg : trot 0.1 m/s + 0.3 kg trên nắp
Độ nhạy (trot 0.15 m/s): đổi lần lượt armature / kp / damping của servo (các số này là ƯỚC TÍNH trong MJCF).

Ghi lại: mô-men từng khớp (max, RMS), % thời gian chạm giới hạn (tính theo giới hạn hiện tại), tốc độ khớp max,
lực bàn chân theo 3 phương (hệ thế giới: max và phân vị 99), độ nghiêng, lề ổn định tĩnh, có ngã không.
Kết quả: results/mechanics/mechanics_<TAG>.json (+ .csv, sensitivity_<TAG>.csv); TAG = v2_3 từ 16/12/2026 (nhánh v2_3,
mô hình CAD v2.3). Bản v2.2 (mechanics_v2_2.*) giữ nguyên, không ghi đè.
Chạy:  python scripts/mechanics_check.py            # --tag v2_3 (mặc định)
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from robotdog.config import CFG  # noqa: E402
from robotdog.gait import TrotGait  # noqa: E402
from robotdog.kinematics import default_feet, feet_to_joints, stand_pose  # noqa: E402
from robotdog.servo_model import ServoTorqueSpeed  # noqa: E402

OUT = ROOT / "results" / "mechanics"
TAG = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else "v2_3"   # 16/12: mô hình hiện hành là CAD v2.3
# 16/12 (D-060): --scene scene_linkage.xml = bản gối vòng kín (mô hình huấn luyện v2.3); mặc định scene.xml (bản tương đương)
SCENE = sys.argv[sys.argv.index("--scene") + 1] if "--scene" in sys.argv else "scene.xml"
LEGS = CFG.leg_names
H_LOW = 0.13
CTRL_DT = 0.02
JN = [f"{l}_{k}" for l in LEGS for k in ("abad", "hip", "knee")]


def load(payload=0.0, armature=None, kp=None, damping=None):
    spec = mujoco.MjSpec.from_file(str(ROOT / "models" / SCENE))
    if payload > 0:
        b = spec.body("base").add_body(name="payload", pos=[0.0, 0.0, 0.056])  # tải đặt trên nắp
        b.mass = payload
        b.inertia = [payload * 1e-3] * 3
        b.explicitinertial = True
    m = spec.compile()
    for j in m.actuator_trnid[:, 0]:          # chỉ khớp có servo (bản vòng kín: khớp gối/thanh đẩy là ổ bi bị động)
        dof = m.jnt_dofadr[j]
        if armature is not None:
            m.dof_armature[dof] = armature
        if damping is not None:
            m.dof_damping[dof] = damping
    if kp is not None:
        m.actuator_gainprm[:, 0] = kp
        m.actuator_biasprm[:, 1] = -kp
    return m, mujoco.MjData(m)


def foot_forces(m, d):
    """Độ lớn lực tiếp xúc trên từng bàn chân theo 3 trục thế giới (N), shape (4, 3)."""
    f = np.zeros((4, 3))
    gids = [m.geom(f"{l}_foot").id for l in LEGS]
    for i in range(d.ncon):
        c = d.contact[i]
        for k, gid in enumerate(gids):
            if gid in (c.geom1, c.geom2):
                fr = np.zeros(6)
                mujoco.mj_contactForce(m, d, i, fr)
                f[k] += np.abs(c.frame.reshape(3, 3).T @ fr[:3])
    return f


def support_margin(m, d, ff):
    """Khoảng cách (m) từ hình chiếu trọng tâm tới cạnh gần nhất của đa giác chống đỡ (bàn chân có lực đứng > 1 N).
    Âm = trọng tâm ở ngoài. NaN nếu < 3 chân chạm."""
    pts = np.array([d.geom_xpos[m.geom(f"{l}_foot").id][:2] for l, fi in zip(LEGS, ff[:, 2]) if fi > 1.0])
    if len(pts) < 3:
        return np.nan
    c = d.subtree_com[m.body("base").id][:2]
    from scipy.spatial import ConvexHull
    h = ConvexHull(pts)
    return float(-np.max(h.equations[:, :2] @ c + h.equations[:, 2]))


def tilt_deg(d):
    w, x, y, z = d.qpos[3:7]
    return float(np.degrees(np.arccos(np.clip(1 - 2 * (x * x + y * y), -1, 1))))


def run(name, targets_fn, T, payload=0.0, skip=0.0, margin=True, **servo):
    m, d = load(payload, **servo)
    ts = ServoTorqueSpeed(m, CFG, enabled=True)
    mujoco.mj_resetDataKeyframe(m, d, 0)
    d.ctrl[:] = stand_pose()
    nsub = int(round(CTRL_DT / m.opt.timestep))
    for _ in range(int(0.5 / m.opt.timestep)):
        ts.apply(m, d)
        mujoco.mj_step(m, d)
    tau, qd, ff, tl, hz, marg, sat = [], [], [], [], [], [], []
    ik_fail, fell = 0, False
    for k in range(int(T / CTRL_DT)):
        t = k * CTRL_DT
        q, ok = targets_fn(t)
        ik_fail += not ok
        d.ctrl[:] = q
        for _ in range(nsub):
            ts.apply(m, d)
            mujoco.mj_step(m, d)
            if t >= skip:
                f = d.actuator_force.copy()
                fr = m.actuator_forcerange
                sat.append((np.abs(f) > 1e-3) & np.where(f >= 0, f >= 0.995 * fr[:, 1], f <= 0.995 * fr[:, 0]))
                tau.append(f)
                qd.append(d.qvel[ts.dof].copy())
                F = foot_forces(m, d)
                ff.append(F)
                tl.append(tilt_deg(d))
                hz.append(d.qpos[2])
                marg.append(support_margin(m, d, F) if margin else np.nan)
        if tilt_deg(d) > 45 or d.qpos[2] < 0.08:
            fell = True
            break
    tau, qd, ff, sat = np.array(tau), np.array(qd), np.array(ff), np.array(sat)
    kind = lambda key: [i for i, j in enumerate(JN) if key in j]
    return dict(scenario=name, payload_kg=payload, servo_override=servo, mass_total_kg=float(sum(m.body_mass)), fell=fell,
                ik_fail_steps=int(ik_fail), duration_s=T,
                tau_max_Nm={j: float(np.abs(tau[:, i]).max()) for i, j in enumerate(JN)},
                tau_rms_Nm={j: float(np.sqrt((tau[:, i] ** 2).mean())) for i, j in enumerate(JN)},
                qvel_max_rads={k: float(np.abs(qd[:, kind(k)]).max()) for k in ("abad", "hip", "knee")},
                tau_max_pct_of_stall=float(np.abs(tau).max() / CFG.servo.stall_torque * 100),
                rms_max_pct_of_stall=float(np.sqrt((tau ** 2).mean(0)).max() / CFG.servo.stall_torque * 100),
                saturation_any_pct=float(sat.any(1).mean() * 100),
                saturation_by_kind_pct={k: float(sat[:, kind(k)].any(1).mean() * 100) for k in ("abad", "hip", "knee")},
                foot_force_max_N={ax: float(ff[:, :, i].max()) for i, ax in enumerate("xyz")},
                foot_force_p99_N={ax: float(np.percentile(ff[:, :, i].max(1), 99)) for i, ax in enumerate("xyz")},
                support_margin_min_mm=float(np.nanmin(marg) * 1e3) if np.any(np.isfinite(marg)) else None,
                tilt_max_deg=float(max(tl)), height_min_m=float(min(hz)), height_max_m=float(max(hz)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if TAG == "v2_2" and (OUT / "mechanics_v2_2.json").exists():
        sys.exit("mechanics_v2_2.* đã có — không ghi đè (dùng --tag khác)")
    q0 = stand_pose()
    home = default_feet()
    g = TrotGait()

    def stand(t):
        return q0, True

    def trot(v):
        return lambda t: feet_to_joints(g.feet((t * g.p.freq) % 1.0, (v, 0.0, 0.0)))

    def stand_up(t):
        h = H_LOW + (CFG.stand_height - H_LOW) * np.clip((t - 1.0) / 1.0, 0, 1) if t >= 1.0 else \
            CFG.stand_height - (CFG.stand_height - H_LOW) * np.clip(t / 1.0, 0, 1)
        return feet_to_joints(default_feet(height=h))

    tri = home[[1, 2, 3], :2].mean(0)
    shift = 0.30 * (tri - home[:, :2].mean(0))     # 30 % quãng tới trọng tâm tam giác (lớn hơn -> abad vào trong của FR vượt 0.06 rad)

    def three_leg(t):
        a = np.clip(t / 1.5, 0, 1)
        f = home.copy()
        f[:, :2] -= a * shift
        if t > 1.5:
            f[0, 2] += 0.030 * np.clip((t - 1.5) / 0.3, 0, 1)
        return feet_to_joints(f)

    R = [run("S1_dung_yen", stand, 3.0),
         run("S2_trot_0.10", trot(0.10), 6.0, skip=1.0, margin=False),
         run("S3_trot_0.15", trot(0.15), 6.0, skip=1.0, margin=False),
         run("S4_trot_0.20", trot(0.20), 6.0, skip=1.0, margin=False),
         run("S5_dung_day", stand_up, 2.5),
         run("S6_dung_3_chan", three_leg, 4.0, skip=1.8),
         run("S7_trot_0.10_tai_0.3kg", trot(0.10), 6.0, payload=0.3, skip=1.0, margin=False)]
    (OUT / f"mechanics_{TAG}.json").write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    hdr = ["scenario", "fell", "tau_max_pct_stall", "rms_max_pct_stall", "sat_any_pct", "sat_hip_pct", "sat_knee_pct", "sat_abad_pct",
           "max_abad_Nm", "max_hip_Nm", "max_knee_Nm", "qvel_max_rads", "Fx_max_N", "Fy_max_N", "Fz_max_N", "Fy_p99_N",
           "tilt_max_deg", "margin_min_mm", "ik_fail_steps"]
    rows = []
    for r in R:
        tm = r["tau_max_Nm"]
        rows.append([r["scenario"], r["fell"], f"{r['tau_max_pct_of_stall']:.0f}", f"{r['rms_max_pct_of_stall']:.0f}",
                     f"{r['saturation_any_pct']:.1f}", *[f"{r['saturation_by_kind_pct'][k]:.1f}" for k in ("hip", "knee", "abad")],
                     *[f"{max(v for k, v in tm.items() if s in k):.2f}" for s in ("abad", "hip", "knee")],
                     f"{max(r['qvel_max_rads'].values()):.2f}",
                     *[f"{r['foot_force_max_N'][a]:.1f}" for a in "xyz"], f"{r['foot_force_p99_N']['y']:.1f}",
                     f"{r['tilt_max_deg']:.1f}", "" if r["support_margin_min_mm"] is None else f"{r['support_margin_min_mm']:.1f}",
                     r["ik_fail_steps"]])
    with open(OUT / f"mechanics_{TAG}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        w.writerows(rows)
    print(" | ".join(hdr))
    for row in rows:
        print(" | ".join(map(str, row)))

    S = []
    for key, vals in (("armature", (0.002, 0.005, 0.01, 0.02)), ("kp", (15.0, 30.0, 60.0)), ("damping", (0.1, 0.3, 0.6))):
        for v in vals:
            r = run(f"sens_{key}_{v}", trot(0.15), 6.0, skip=1.0, margin=False, **{key: v})
            S.append([key, v, r["fell"], f"{r['saturation_any_pct']:.1f}", f"{r['rms_max_pct_of_stall']:.0f}", f"{r['tau_max_pct_of_stall']:.0f}"])
    with open(OUT / f"sensitivity_{TAG}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["param", "value", "fell", "sat_any_pct", "rms_max_pct_stall", "tau_max_pct_stall"])
        w.writerows(S)
    print("\nĐộ nhạy (trot 0.15 m/s): param, value, fell, sat %, RMS % kẹt, max % kẹt")
    for s in S:
        print("  ", s)


if __name__ == "__main__":
    main()
