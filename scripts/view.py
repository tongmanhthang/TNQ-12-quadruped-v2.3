"""Mở cửa sổ MuJoCo để xem robot.

  python scripts/view.py                    # robot đứng; tab "Control" bên phải có 12 thanh trượt điều khiển từng khớp
  python scripts/view.py --gait --vx 0.2    # chạy dáng đi trot gốc
  python scripts/view.py --policy runs/residual_s0 --vx 0.2   # chạy chính sách đã huấn luyện
  --- thêm 16/12/2026 (v2.3) ---
  python scripts/view.py --gait --vx -0.10                  # lùi (vx âm)
  python scripts/view.py --gait --vy 0.05                   # đi ngang trái;  --wz 0.5 = quay trái
  python scripts/view.py --gait --cycle 6                   # đổi hướng mỗi 6 s: tiến, lùi, trái, phải, quay trái/phải, chéo
  python scripts/view.py --latest ttcs_residual_dr_s0_v23 --vx 0.15   # checkpoint MỚI NHẤT của lượt đang huấn luyện,
                                                            # tự nạp lại checkpoint mới mỗi --reload phút (mặc định 3)
  python scripts/view.py --latest auto --vx 0.15            # tự theo lượt *_v23 đang huấn luyện (chuyển lượt khi có lượt mới)
  python scripts/view.py --policy runs/<tên>/ckpt/ppo_1200000_steps.zip   # một checkpoint cụ thể
  Mô hình gối vòng kín (D-060, thấy thanh đẩy chuyển động): đặt TNQ_SCENE=scene_linkage.xml trước lệnh.

Phím trong viewer: Space = tạm dừng, Backspace = reset, chuột phải kéo = xoay, cuộn = zoom.
Viewer chỉ dùng 1 luồng CPU (OMP/torch 1 luồng) để không làm chậm huấn luyện chạy song song.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import mujoco  # noqa: E402
import mujoco.viewer  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from robotdog.env import CONTROL_DT, EnvConfig, SCENE, TNQ12Env  # noqa: E402

# lệnh (vx, vy, wz) khi --cycle: các hướng đã kiểm hình học trong scripts/check_gait_directions.py (D-056)
CYCLE = [("tiến 0.15", (0.15, 0.0, 0.0)), ("lùi 0.10", (-0.10, 0.0, 0.0)), ("ngang trái 0.05", (0.0, 0.05, 0.0)),
         ("ngang phải 0.05", (0.0, -0.05, 0.0)), ("quay trái 0.5", (0.0, 0.0, 0.5)), ("quay phải 0.5", (0.0, 0.0, -0.5)),
         ("chéo trái", (0.10, 0.05, 0.0)), ("chéo phải", (0.10, -0.05, 0.0))]


def newest_model(run: Path):
    """final_model.zip nếu có, không thì checkpoint có số bước lớn nhất trong runs/<tên>/ckpt/."""
    if (run / "final_model.zip").exists():
        return run / "final_model.zip"
    cks = sorted(run.glob("ckpt/ppo_*_steps.zip"), key=lambda p: int(p.stem.split("_")[1]))
    return cks[-1] if cks else None


def run_dir(name: str):
    """--latest auto: lượt *_v23 có checkpoint mới ghi gần nhất (theo dõi chuỗi huấn luyện chuyển sang lượt kế)."""
    if name != "auto":
        return ROOT / "runs" / name
    best, tb = None, -1.0
    for r in (ROOT / "runs").glob("*_v23"):
        m = newest_model(r)
        if m is not None and m.stat().st_mtime > tb:
            best, tb = r, m.stat().st_mtime
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gait", action="store_true")
    ap.add_argument("--policy", default=None, help="thư mục run (dùng final_model.zip) hoặc file .zip")
    ap.add_argument("--latest", default=None, help="tên run trong runs/: luôn dùng checkpoint mới nhất, tự nạp lại")
    ap.add_argument("--reload", type=float, default=3.0, help="phút giữa 2 lần kiểm checkpoint mới (với --latest)")
    ap.add_argument("--vx", type=float, default=0.2)
    ap.add_argument("--vy", type=float, default=0.0)
    ap.add_argument("--wz", type=float, default=0.0)
    ap.add_argument("--cycle", type=float, default=0.0, help="đổi hướng mỗi N giây theo danh sách CYCLE (0 = tắt)")
    a = ap.parse_args()

    if not a.gait and not a.policy and not a.latest:   # chỉ xem + điều khiển khớp bằng thanh trượt
        m = mujoco.MjModel.from_xml_path(str(SCENE.parent / os.environ.get("TNQ_SCENE", "scene.xml")))
        d = mujoco.MjData(m)
        mujoco.mj_resetDataKeyframe(m, d, 0)
        mujoco.viewer.launch(m, d)
        return

    state = {"model": None, "path": None, "t_check": 0.0}
    if a.policy or a.latest:
        import torch
        torch.set_num_threads(1)
        from stable_baselines3 import PPO

    def load(path):
        state["model"] = PPO.load(path, device="cpu")
        state["path"] = path
        print(f"[view] nạp {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}", flush=True)

    if a.policy:
        p = Path(a.policy)
        load(p if p.suffix == ".zip" else p / "final_model.zip")
    elif a.latest:
        while (run := run_dir(a.latest)) is None or (p := newest_model(run)) is None:
            print(f"[view] chưa có checkpoint ({a.latest}) — chờ 30 s…", flush=True)
            time.sleep(30)
        load(p)
        state["t_check"] = time.time()

    env = TNQ12Env(EnvConfig(resample_s=0))
    cmd_i = 0
    env.fixed_cmd = list(CYCLE[0][1]) if a.cycle else [a.vx, a.vy, a.wz]
    if a.cycle:
        print(f"[view] hướng: {CYCLE[0][0]}", flush=True)
    obs, _ = env.reset(seed=0)
    t_seg = time.time()
    with mujoco.viewer.launch_passive(env.model, env.data) as v:
        v.cam.type = mujoco.mjtCamera.mjCAMERA_TRACKING
        v.cam.trackbodyid = env.base_id
        v.cam.distance = 1.0
        while v.is_running():
            t0 = time.time()
            if a.latest and t0 - state["t_check"] > 60 * a.reload:
                state["t_check"] = t0
                r = run_dir(a.latest)
                p = newest_model(r) if r is not None else None
                if p is not None and p != state["path"]:
                    load(p)
            if a.cycle and t0 - t_seg > a.cycle:
                t_seg, cmd_i = t0, (cmd_i + 1) % len(CYCLE)
                env.fixed_cmd = list(CYCLE[cmd_i][1])
                env.cmd = np.array(env.fixed_cmd, float)
                print(f"[view] hướng: {CYCLE[cmd_i][0]}", flush=True)
            act = np.zeros(12) if state["model"] is None else state["model"].predict(obs, deterministic=True)[0]
            obs, r, done, trunc, info = env.step(act)
            if done or trunc:
                obs, _ = env.reset()
            v.sync()
            time.sleep(max(0.0, CONTROL_DT - (time.time() - t0)))


if __name__ == "__main__":
    main()
