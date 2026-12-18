"""Huấn luyện chính sách PPO (Stable-Baselines3) cho TNQ-12.

Ví dụ:
  python scripts/train.py --smoke                              # chạy thử 20k bước (~1-2 phút) để kiểm tra
  python scripts/train.py --steps 3000000 --envs 8             # TTCS: đi thẳng trên nền phẳng
  python scripts/train.py --steps 5000000 --envs 8 --dr        # NCKH đề tài 2: ngẫu nhiên khối lượng/ma sát/tải
  python scripts/train.py --mode joint --steps 20000000        # RL thuần (không dáng đi gốc) để so sánh

Kết quả nằm trong runs/<tên>/: model cuối, checkpoint, monitor.csv (phần thưởng từng episode),
tensorboard (xem bằng: tensorboard --logdir runs).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from stable_baselines3 import PPO  # noqa: E402
from stable_baselines3.common.callbacks import CheckpointCallback  # noqa: E402
from stable_baselines3.common.vec_env import DummyVecEnv, SubprocVecEnv, VecMonitor  # noqa: E402

from robotdog.env import EnvConfig, TNQ12Env  # noqa: E402


def make_env(ecfg, seed):
    def _f():
        return TNQ12Env(ecfg, seed=seed)
    return _f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default=None)
    ap.add_argument("--mode", default="residual", choices=["residual", "joint"])
    ap.add_argument("--steps", type=int, default=3_000_000)
    ap.add_argument("--envs", type=int, default=8)
    ap.add_argument("--dr", action="store_true", help="bật ngẫu nhiên hoá khối lượng, ma sát, tải, đẩy, nhiễu, trễ")
    ap.add_argument("--turn", action="store_true", help="học thêm đi ngang và quay (dải cũ, vượt giới hạn đã kiểm v2.3)")
    ap.add_argument("--omni", action="store_true",
                    help="đi đa hướng trong giới hạn đã kiểm v2.3 (D-056): vx -0.15..0.15, vy -0.05..0.05, yaw -0.5..0.5")
    ap.add_argument("--scene", default=None, help="scene.xml (bản tương đương, mặc định) hoặc scene_linkage.xml (gối vòng kín, D-060)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--reward-version", type=int, default=1, choices=[1, 2, 3], help="phiên bản phần thưởng (D-042); 3 = hàm thưởng gốc ví dụ Leika (B2, 17/12)")
    ap.add_argument("--resume", default=None,
                    help="huấn luyện tiếp từ file .zip (giữ bộ đếm bước; --steps = số bước THÊM), vd runs/<run>/final_model.zip")
    ap.add_argument("--env-seed-offset", type=int, default=0,
                    help="cộng vào seed môi trường (dùng khi --resume để không lặp lại chuỗi ngẫu nhiên của lần đầu)")
    ap.add_argument("--log-std-init", type=float, default=-2.0,
                    help="độ lệch chuẩn ban đầu của nhiễu thăm dò (log). -2.0 -> 0.135 x 30 mm = 4 mm ở bàn chân (residual)")
    a = ap.parse_args()
    if a.smoke:
        a.steps, a.envs = 20_000, 2

    ec = EnvConfig(mode=a.mode, reward_version=a.reward_version)
    if a.scene:
        ec.scene = a.scene
    if a.turn and a.omni:
        ap.error("chọn --turn hoặc --omni, không dùng cả hai")
    if a.turn:
        ec.vy_range, ec.yaw_range, ec.vx_range = (-0.1, 0.1), (-0.8, 0.8), (-0.1, 0.30)
    if a.omni:
        ec.vx_range, ec.vy_range, ec.yaw_range = (-0.15, 0.15), (-0.05, 0.05), (-0.5, 0.5)
    if a.dr:
        ec.mass_range, ec.friction_range, ec.payload_range = (0.85, 1.15), (0.4, 1.2), (0.0, 0.8)
        ec.push, ec.obs_noise, ec.latency_steps = True, 0.02, 1

    name = a.name or f"{a.mode}{'_dr' if a.dr else ''}{'_turn' if a.turn else ''}{'_omni' if a.omni else ''}_s{a.seed}"
    out = ROOT / "runs" / name
    out.mkdir(parents=True, exist_ok=True)
    (out / "env_config.json").write_text(json.dumps(asdict(ec), indent=2), encoding="utf-8")

    fns = [make_env(ec, a.seed * 100 + i + a.env_seed_offset) for i in range(a.envs)]
    venv = SubprocVecEnv(fns) if a.envs > 1 and not a.smoke else DummyVecEnv(fns)
    venv = VecMonitor(venv, str(out / "monitor.csv"), info_keywords=())

    if a.resume:
        model = PPO.load(a.resume, env=venv, device="cpu", tensorboard_log=str(ROOT / "runs" / "tb"))
        model.set_random_seed(a.seed + a.env_seed_offset)
        print(f"Huấn luyện tiếp từ {a.resume} (đã có {model.num_timesteps} bước)")
    else:
        model = PPO(
            "MlpPolicy", venv, seed=a.seed, verbose=1, device="cpu",
            n_steps=1024, batch_size=4096 if not a.smoke else 512, n_epochs=5,
            learning_rate=3e-4, gamma=0.99, gae_lambda=0.95, clip_range=0.2,
            ent_coef=0.0, vf_coef=0.5, max_grad_norm=1.0,
            policy_kwargs=dict(net_arch=dict(pi=[128, 128], vf=[256, 256]), log_std_init=a.log_std_init),
            tensorboard_log=str(ROOT / "runs" / "tb"),
        )
    t0 = time.time()
    model.learn(a.steps, tb_log_name=name, reset_num_timesteps=not a.resume,
                callback=CheckpointCallback(max(200_000 // a.envs, 1000), str(out / "ckpt"), name_prefix="ppo"))
    model.save(out / "final_model")
    print(f"Xong {a.steps} bước trong {(time.time() - t0) / 60:.1f} phút -> {out / 'final_model.zip'}")


if __name__ == "__main__":
    main()
