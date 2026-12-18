"""B1 (17/12/2026): đánh giá ví dụ gốc Leika (robot spot_pico) sau khi huấn luyện bằng train_mj.py nguyên bản.

Chạy từ thư mục simulation của Leika:
  python ~/leika_baseline/danh_gia_leika.py <run_dir> --out ~/leika_baseline/ket_qua
Nền phẳng, không DR. Mỗi lệnh vx: 10 lượt × 10 s cho (a) dáng đi giải tích (action = 0) và (b) policy PPO.
"Đạt" dùng đúng định nghĩa thành công của Leika: không ngã và trung bình exp-kernel bám vận tốc ≥ 0.5
(SUCCESS_TRACKING trong quadruped_mj_env.py). Ghi thêm một video 10 s ở vx 0.05.
"""
import argparse
import csv
import os

import imageio.v2 as imageio
import mujoco
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize

from src.envs.quadruped_mj_env import make_env, SUCCESS_TRACKING
from src.sim.mj_runtime import CONTROL_DT


def norm(vn, obs):
    return np.clip((obs - vn.obs_rms.mean) / np.sqrt(vn.obs_rms.var + vn.epsilon), -vn.clip_obs, vn.clip_obs).astype(np.float32)


def rollout(env, policy, vn, vx, seconds, seed, frames=None, renderer=None, cam=None):
    env.fixed_command = np.array([vx, 0.0, 0.0], dtype=np.float32)
    obs, _ = env.reset(seed=seed)
    d = env.sim.data
    p0 = d.qpos[0:3].copy()
    fwd, rv, n, fell = [], [], 0, False
    for _ in range(int(seconds / CONTROL_DT)):
        a = np.zeros(12, np.float32) if policy is None else policy.predict(norm(vn, obs), deterministic=True)[0]
        obs, r, term, trunc, info = env.step(a)
        fwd.append(info["fwd"]); rv.append(info["r_vel"] / 3.0); n += 1
        if frames is not None:
            renderer.update_scene(d, cam); frames.append(renderer.render())
        if term:
            fell = True
            break
        if trunc:
            break
    disp = d.qpos[0:3] - p0
    trk = float(np.mean(rv))
    return dict(vx_cmd=vx, seed=seed, steps=n, fell=int(fell), v_fwd=float(np.mean(fwd)),
                disp_xy=float(np.hypot(disp[0], disp[1])), tracking=trk,
                success=int((not fell) and trk >= SUCCESS_TRACKING))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--episodes", type=int, default=10)
    ap.add_argument("--seconds", type=float, default=10.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    mp = os.path.join(a.run_dir, "final_model.zip")
    model = PPO.load(mp, device="cpu")
    vn = VecNormalize.load(os.path.join(a.run_dir, "vecnormalize.pkl"), DummyVecEnv([make_env()]))
    env = make_env(seed=0)()
    rows = []
    for ctrl, pol in (("gait", None), ("ppo", model)):
        for vx in (0.03, 0.05, 0.07):
            for k in range(a.episodes):
                r = rollout(env, pol, vn, vx, a.seconds, 1000 + k)
                r["ctrl"] = ctrl
                rows.append(r)
            sel = [r for r in rows if r["ctrl"] == ctrl and r["vx_cmd"] == vx]
            print(f"{ctrl:5s} vx {vx:.2f}: đạt {sum(r['success'] for r in sel)}/{len(sel)}, ngã {sum(r['fell'] for r in sel)}, "
                  f"v_fwd TB {np.mean([r['v_fwd'] for r in sel]):+.4f}, bám TB {np.mean([r['tracking'] for r in sel]):.2f}", flush=True)
    with open(os.path.join(a.out, "leika_eval.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    # video 10 s policy, vx 0.05
    ren = mujoco.Renderer(env.sim.model, 480, 640)
    cam = mujoco.MjvCamera(); cam.type = mujoco.mjtCamera.mjCAMERA_TRACKING
    cam.trackbodyid = 1; cam.distance, cam.azimuth, cam.elevation = 0.6, 135, -20
    frames = []
    r = rollout(env, model, vn, 0.05, a.seconds, 2000, frames, ren, cam)
    imageio.mimsave(os.path.join(a.out, "leika_goc_ppo_vx0.05.mp4"), frames, fps=int(round(1 / CONTROL_DT)))
    print("video:", r)


if __name__ == "__main__":
    main()
