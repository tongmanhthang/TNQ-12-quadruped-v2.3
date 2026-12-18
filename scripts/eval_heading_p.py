"""B4 (tuỳ chọn, 17/12/2026): bộ giữ hướng P NGOÀI policy cho đi ngang — không huấn luyện thêm.

Lệnh quay wz = clip(−KP · yaw, ±WZ_MAX), yaw = góc lệch hướng thân so với lúc bắt đầu (rad), cập nhật mỗi chu kỳ 20 ms;
vx, vy giữ nguyên lệnh. So với không có bộ giữ hướng (wz = 0). KP, WZ_MAX đặt trước khi chạy (D-063), không dò.
Policy: 6 policy đa hướng _v23 (dr/nodr × 3 seed). Lệnh: trái (0, +0.05), phải (0, −0.05), chéo trái (0.10, +0.05).
10 lượt × 10 s, seed 5000+k, môi trường danh nghĩa.

  python scripts/eval_heading_p.py   -> results/v2_3opt/heading_p/{episodes,summary}.csv
"""
from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
os.environ.setdefault("TNQ_SCENE", "scene_linkage.xml")
from robotdog.env import CONTROL_DT, EnvConfig, TNQ12Env  # noqa: E402
import evaluate as EV  # noqa: E402

OUT = ROOT / "results" / "v2_3opt" / "heading_p"
KP, WZ_MAX = 1.0, 0.5            # wz max = dải yaw đã huấn luyện (D-056)
CMDS = [("trai_0.05", 0.0, 0.05), ("phai_0.05", 0.0, -0.05), ("cheo_trai", 0.10, 0.05)]


def yaw_of(q):
    w, x, y, z = q
    return float(np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))


def job(args):
    name, run, d, vx, vy, hp, seed = args
    import torch
    torch.set_num_threads(1)
    pol = EV.load_policy(run)
    env = TNQ12Env(EnvConfig(resample_s=0))
    env.fixed_cmd = [vx, vy, 0.0]
    obs, _ = env.reset(seed=seed)
    y0 = yaw_of(env.data.qpos[3:7]); p0 = env.data.qpos[0:2].copy()
    fell, VY, SAT = False, [], []
    for _ in range(int(10.0 / CONTROL_DT)):
        if hp:
            e = np.arctan2(np.sin(yaw_of(env.data.qpos[3:7]) - y0), np.cos(yaw_of(env.data.qpos[3:7]) - y0))
            env.cmd[2] = float(np.clip(-KP * e, -WZ_MAX, WZ_MAX))
            obs = obs.copy(); obs[22] = env.cmd[2]   # quan sát chứa lệnh: [g3, w3, q12, sin, cos, cmd3, a12] -> wz ở vị trí 22
        obs, r, done, trunc, info = env.step(pol(obs))
        VY.append(info["vy"]); SAT.append(info["sat_frac"])
        if done:
            fell = True; break
    yaw = np.degrees(np.arctan2(np.sin(yaw_of(env.data.qpos[3:7]) - y0), np.cos(yaw_of(env.data.qpos[3:7]) - y0)))
    disp = env.data.qpos[0:2] - p0
    env.close()
    return dict(controller=name, cmd=d, heading_p=int(hp), seed=seed, fell=int(fell), yaw_end_deg=float(yaw),
                yaw_abs=float(abs(yaw)), vy_mean=float(np.mean(VY[50:])), dx=float(disp[0]), dy=float(disp[1]),
                tau_sat=float(100 * np.mean(SAT)))


def main():
    # vị trí cmd trong quan sát: 3 (g) + 3 (w) + 12 (q) + 2 (pha) = 20 -> cmd = obs[20:23], wz = obs[22]
    assert 20 + 2 == 22
    jobs = []
    for v in ("dr", "nodr"):
        for s in (0, 1, 2):
            run = ROOT / "runs" / f"ttcs_omni_{v}_s{s}_v23"
            if (run / "final_model.zip").exists():
                for d, vx, vy in CMDS:
                    for hp in (0, 1):
                        jobs += [(f"omni_{v}_s{s}", str(run), d, vx, vy, hp, 5000 + k) for k in range(10)]
    print(f"heading P: {len(jobs)} lượt (KP={KP}, wz_max={WZ_MAX})", flush=True)
    from multiprocessing import get_context
    with get_context("forkserver").Pool(12) as pool:
        rows = list(pool.imap_unordered(job, jobs, chunksize=2))
    rows.sort(key=lambda r: (r["controller"], r["cmd"], r["heading_p"], r["seed"]))
    OUT.mkdir(parents=True, exist_ok=True)
    EV.write_csv(OUT / "episodes.csv", rows)
    summ = []
    for g in ("omni_dr", "omni_nodr"):
        for d, _, _ in CMDS:
            for hp in (0, 1):
                sel = [r for r in rows if r["controller"].startswith(g + "_") and r["cmd"] == d and r["heading_p"] == hp]
                if not sel:
                    continue
                summ.append(dict(group=g, cmd=d, heading_p=hp, n=len(sel), fell=sum(r["fell"] for r in sel),
                                 yaw_abs_mean=float(np.mean([r["yaw_abs"] for r in sel])),
                                 yaw_abs_max=float(np.max([r["yaw_abs"] for r in sel])),
                                 vy_mean=float(np.mean([r["vy_mean"] for r in sel])),
                                 dy_mean=float(np.mean([r["dy"] for r in sel])),
                                 tau_sat=float(np.mean([r["tau_sat"] for r in sel]))))
                s = summ[-1]
                print(f"  {g:9s} {d:10s} P={hp}: |yaw| TB {s['yaw_abs_mean']:5.1f}° max {s['yaw_abs_max']:5.1f}°, "
                      f"vy {s['vy_mean']:+.3f}, dy {s['dy_mean']:+.2f} m, ngã {s['fell']}, bão hoà {s['tau_sat']:.1f} %")
    EV.write_csv(OUT / "summary.csv", summ)
    print("->", OUT)


if __name__ == "__main__":
    main()
