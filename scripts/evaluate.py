"""Đánh giá chính sách (hoặc dáng đi gốc) + quay video + xuất số liệu.

Ví dụ:
  python scripts/evaluate.py --gait-only --vx 0.2               # dáng đi gốc, không RL
  python scripts/evaluate.py runs/residual_s0 --vx 0.2 --video  # chính sách đã huấn luyện, lưu mp4
  python scripts/evaluate.py runs/residual_s0 --sweep           # bảng số liệu nhiều vận tốc (cho báo cáo)
  python scripts/evaluate.py runs/residual_s0 --vx 0.15 --episodes 10            # 10 lượt (seed 0..9)
  python scripts/evaluate.py runs/residual_s0 --vx 0.15 --mass 1.2 --friction 0.3 --payload 0.8
  python scripts/evaluate.py runs/residual_s0 --vx 0.15 --trace  # lưu góc khớp/mô-men từng bước (.npz)
  python scripts/evaluate.py --suite                             # bộ đánh giá đầy đủ cho báo cáo (xem suite())

Chỉ số đánh giá (đưa vào báo cáo):
  v_mean     : vận tốc tiến trung bình trong HỆ THÂN (m/s), bỏ 1 s đầu
  v_err      : |v_mean - v_lệnh|
  dist       : toạ độ x cuối (m) trong hệ thế giới (hướng xuất phát)
  lateral    : độ lệch ngang cuối y (m) - robot có đi thẳng không
  roll/pitch : độ nghiêng thân (độ, RMS)
  tau_sat    : % thời gian (tính ở mọi bước con 2 ms) có khớp chạm giới hạn mô-men servo (giới hạn theo tốc độ nếu bật)
  fell       : có ngã không
  --- thêm 11/12/2026 (Ubuntu) ---
  v_fwd      : vận tốc thực theo hướng xuất phát = dist / thời gian sống (m/s) - không bị "ảo" khi robot quay
  tau_max    : mô-men khớp lớn nhất |tau| (N·m) trong cả lượt, lấy mẫu ở cuối mỗi chu kỳ điều khiển 20 ms
  tau_p99    : phân vị 99 của mô-men lớn nhất mỗi chu kỳ (N·m)
               (lưu ý: thường = giới hạn 1.79 N·m vì servo hay chạm trần -> dùng thêm tau_rms để so sánh)
  tau_rms    : RMS |tau| của 12 khớp trong cả lượt (N·m) - mức tải trung bình
  tau_knee_rms: RMS |tau| riêng 4 khớp gối (N·m) - khớp chịu tải nặng nhất
  t_alive    : thời gian trước khi ngã (s); = thời gian thử nếu không ngã
  seed, mass, friction, payload : cấu hình của lượt (mass = hệ số nhân khối lượng mọi khâu, payload kg trên lưng)

  --- thêm 16/12/2026 (CAD v2.3, đi đa hướng D-056) ---
  vy_cmd, wz_cmd : lệnh ngang (m/s) / quay (rad/s); --vx được phép âm (lùi)
  vy_mean, wz_mean: vận tốc ngang (hệ thân) / vận tốc quay quanh trục đứng trung bình, bỏ 1 s đầu
  vy_err, wz_err : |vy_mean - vy_cmd|, |wz_mean - wz_cmd|;  v_err_xy = sqrt((vx_mean-vx)² + (vy_mean-vy)²)
  tilt_max   : góc nghiêng thân lớn nhất (độ) so với phương thẳng đứng
  yaw_end    : góc quay thân cuối lượt (độ) so với hướng xuất phát
  Ví dụ:  python scripts/evaluate.py --gait-only --vx -0.10            # lùi
          python scripts/evaluate.py --gait-only --dirs --episodes 10  # 10 hướng chuẩn (DIRS) -> results/v2_3/…
          python scripts/evaluate.py --suite --suite-dir results/v2_3/eval_suite --run-suffix _v23 --loads 0,0.2,0.3,0.4,0.5,0.6,0.8,1.0,1.2
          python scripts/evaluate.py --dirs-suite --suite-dir results/v2_3/eval_suite --run-suffix _v23

Ghi chú: ngoài --mass/--friction/--payload, đánh giá KHÔNG bật đẩy, nhiễu IMU, trễ (môi trường danh nghĩa).
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from robotdog.config import CFG  # noqa: E402,F401
from robotdog.env import CONTROL_DT, EnvConfig, TNQ12Env  # noqa: E402

_POLICY_CACHE = {}


def load_policy(run):
    if run is None:
        return None
    if run in _POLICY_CACHE:
        return _POLICY_CACHE[run]
    from stable_baselines3 import PPO
    p = Path(run)
    z = p if p.suffix == ".zip" else p / "final_model.zip"
    model = PPO.load(z, device="cpu")
    pol = lambda o: model.predict(o, deterministic=True)[0]  # noqa: E731
    _POLICY_CACHE[run] = pol
    return pol


def make_ecfg(mass=None, friction=None, payload=None, stress=False):
    """Môi trường danh nghĩa (lệnh cố định) với khối lượng/ma sát/tải cố định nếu có.
    stress=True: bật nhiễu như lúc huấn luyện DR (đẩy ngẫu nhiên ±15 N, nhiễu IMU 0.02, trễ 0–1 chu kỳ)."""
    return EnvConfig(resample_s=0,
                     mass_range=None if mass is None else (mass, mass),
                     friction_range=None if friction is None else (friction, friction),
                     payload_range=None if payload is None else (payload, payload),
                     push=stress, obs_noise=0.02 if stress else 0.0, latency_steps=1 if stress else 0)


def rollout(policy, vx, seconds=10.0, seed=0, video=None, ecfg=None, trace=None, vy=0.0, wz=0.0):
    env = TNQ12Env(ecfg or EnvConfig(resample_s=0), render_mode="rgb_array" if video else None)
    env.fixed_cmd = [vx, vy, wz]
    obs, _ = env.reset(seed=seed)
    frames, V, RP, sat, TAU, TABS, VY, WZ, TILT = [], [], [], [], [], [], [], [], []
    tr = {"t": [], "q": [], "q_cmd": [], "tau": [], "tau_lo": [], "tau_hi": [], "vx": []} if trace else None
    fell = False
    t = -1
    for t in range(int(seconds / CONTROL_DT)):
        a = np.zeros(12) if policy is None else policy(obs)
        obs, r, done, trunc, info = env.step(a)
        V.append(info["vx"])
        VY.append(info["vy"])
        WZ.append(info["wz"])
        g = obs[:3]
        gz = env.base_state()[3][2]          # thành phần z của trọng lực trong hệ thân (không nhiễu)
        TILT.append(float(np.degrees(np.arccos(np.clip(-gz, -1, 1)))))
        RP.append([np.degrees(np.arcsin(np.clip(g[1], -1, 1))), np.degrees(np.arcsin(np.clip(-g[0], -1, 1)))])
        sat.append(info["sat_frac"])
        TAU.append(info["tau_max"])
        TABS.append(np.abs(env.data.actuator_force).copy())
        if tr is not None:
            m, d = env.model, env.data
            tr["t"].append((t + 1) * CONTROL_DT)
            tr["q"].append(d.qpos[env.leg_qadr].copy())
            tr["q_cmd"].append(d.ctrl.copy())
            tr["tau"].append(d.actuator_force.copy())
            tr["tau_lo"].append(m.actuator_forcerange[:, 0].copy())
            tr["tau_hi"].append(m.actuator_forcerange[:, 1].copy())
            tr["vx"].append(info["vx"])
        if video and t % 2 == 0:
            frames.append(env.render())
        if done:
            fell = True
            break
    x, y = env.data.qpos[0], env.data.qpos[1]
    qw, qx, qy, qz = env.data.qpos[3:7]
    yaw_end = float(np.degrees(np.arctan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy ** 2 + qz ** 2))))
    if video and frames:
        import imageio
        imageio.mimsave(video, frames, fps=int(1 / CONTROL_DT / 2))
    if tr is not None:
        np.savez_compressed(trace, **{k: np.array(v) for k, v in tr.items()}, vx_cmd=vx,
                            joint_names=np.array([f"{l}_{j}" for l in ("FL", "FR", "RL", "RR")
                                                  for j in ("abad", "hip", "knee")]))
    env.close()
    t_alive = (t + 1) * CONTROL_DT
    cut = (lambda A: np.array(A[50:]) if len(A) > 60 else np.array(A))
    V, VY, WZ = cut(V), cut(VY), cut(WZ)
    RP = np.array(RP)
    TAU = np.array(TAU)
    TABS = np.array(TABS)
    return dict(vx_cmd=vx, v_mean=float(V.mean()), v_err=float(abs(V.mean() - vx)), dist=float(x),
                lateral=float(y), roll_rms=float(np.sqrt((RP[:, 0] ** 2).mean())),
                pitch_rms=float(np.sqrt((RP[:, 1] ** 2).mean())), tau_sat=float(100 * np.mean(sat)), fell=fell,
                v_fwd=float(x / t_alive), tau_max=float(TAU.max()), tau_p99=float(np.percentile(TAU, 99)),
                tau_rms=float(np.sqrt((TABS ** 2).mean())), tau_knee_rms=float(np.sqrt((TABS[:, 2::3] ** 2).mean())),
                t_alive=float(t_alive), seed=seed,
                vy_cmd=vy, wz_cmd=wz, vy_mean=float(VY.mean()), wz_mean=float(WZ.mean()),
                vy_err=float(abs(VY.mean() - vy)), wz_err=float(abs(WZ.mean() - wz)),
                v_err_xy=float(np.hypot(V.mean() - vx, VY.mean() - vy)), tilt_max=float(max(TILT)), yaw_end=yaw_end)


def write_csv(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


# ============================================================ bộ đánh giá đầy đủ (--suite)
SUITE_SPEEDS = [0.05, 0.10, 0.15]
SUITE_MASS = [0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3]
SUITE_FRIC = [0.2, 0.3, 0.4, 0.6, 0.8, 1.0, 1.2, 1.5]
SUITE_LOAD = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2]
NOMINAL = dict(mass=1.0, friction=1.0, payload=0.0)   # ma sát danh nghĩa của mô hình = 1.0 (max(nền 1.0, chân 0.9))


def _job(args):
    ctrl, run, vx, seed, seconds, mass, fric, load, part = args[:9]
    vy, wz = (args[9], args[10]) if len(args) > 9 else (0.0, 0.0)
    stress = part.startswith("stress")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    import torch
    torch.set_num_threads(1)
    pol = load_policy(run)
    res = rollout(pol, vx, seconds, seed=seed, ecfg=make_ecfg(mass, fric, load, stress=stress), vy=vy, wz=wz)
    return dict(part=part, controller=ctrl, mass=mass, friction=fric, payload=load, **res)


def suite_controllers():
    """gait = dáng đi gốc; nodr_sK / dr_sK = runs/<PREFIX>_{nodr,dr}_sK/final_model.zip (chỉ lấy run đã có).
    PREFIX = biến môi trường TNQ_RUN_PREFIX (mặc định ttcs_residual = reward v1; ttcs_rv2_residual = reward v2)."""
    prefix = os.environ.get("TNQ_RUN_PREFIX", "ttcs_residual")
    suffix = os.environ.get("TNQ_RUN_SUFFIX", "")          # "_v23": lượt huấn luyện trên CAD v2.3 (16/12)
    ctrls = [("gait", "gait", None)]
    for v in ("nodr", "dr"):
        for s in (0, 1, 2):
            run = ROOT / "runs" / f"{prefix}_{v}_s{s}{suffix}"
            if (run / "final_model.zip").exists():
                ctrls.append((f"{v}_s{s}", v, str(run)))
    return ctrls


def suite(out_dir, seconds=10.0, ep_main=10, ep_1d=10, ep_2d=5, workers=None):
    """1) main: vx 0.05/0.10/0.15 × ep_main lượt, môi trường danh nghĩa.
    2) robust_1d: vx 0.15, quét riêng từng yếu tố (mass | friction | payload), các yếu tố khác danh nghĩa.
    3) heatmap_fric_load (mass 1.0) và heatmap_mass_load (friction 1.0): vx 0.15, ep_2d lượt mỗi ô.
    Lượt thứ k dùng seed k (cùng seed cho mọi bộ điều khiển -> cùng pha dáng đi ban đầu, cùng vị trí tải)."""
    from multiprocessing import get_context
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ctrls = suite_controllers()
    jobs = []
    for name, grp, run in ctrls:
        for vx in SUITE_SPEEDS:
            for k in range(ep_main):
                jobs.append((name, run, vx, k, seconds, None, None, None, "main"))
        for fac, vals in (("mass", SUITE_MASS), ("friction", SUITE_FRIC), ("payload", SUITE_LOAD)):
            for val in vals:
                cfg = dict(NOMINAL, **{fac: val})
                for k in range(ep_1d):
                    jobs.append((name, run, 0.15, k, seconds, cfg["mass"], cfg["friction"], cfg["payload"], f"robust_{fac}"))
        for fr in SUITE_FRIC:
            for ld in SUITE_LOAD:
                for k in range(ep_2d):
                    jobs.append((name, run, 0.15, k, seconds, 1.0, fr, ld, "heat_fric_load"))
        for ms in SUITE_MASS:
            for ld in SUITE_LOAD:
                for k in range(ep_2d):
                    jobs.append((name, run, 0.15, k, seconds, ms, 1.0, ld, "heat_mass_load"))
    print(f"suite: {len(ctrls)} bộ điều khiển {[c[0] for c in ctrls]}, {len(jobs)} lượt", flush=True)
    rows = []
    with get_context("forkserver").Pool(workers or os.cpu_count()) as pool:
        for i, r in enumerate(pool.imap_unordered(_job, jobs, chunksize=4)):
            r["group"] = next(g for n, g, _ in ctrls if n == r["controller"])
            rows.append(r)
            if (i + 1) % 500 == 0:
                print(f"  {i + 1}/{len(jobs)}", flush=True)
    rows.sort(key=lambda r: (r["part"], r["controller"], r["vx_cmd"], str(r["mass"]), str(r["friction"]),
                             str(r["payload"]), r["seed"]))
    write_csv(out / "suite_episodes.csv", rows)
    print("->", out / "suite_episodes.csv")
    return rows


# ============================================================ đánh giá theo hướng (16/12/2026, D-056)
DIRS = [("tien_0.10", 0.10, 0.0, 0.0), ("tien_0.15", 0.15, 0.0, 0.0), ("lui_0.10", -0.10, 0.0, 0.0),
        ("lui_0.15", -0.15, 0.0, 0.0), ("trai_0.05", 0.0, 0.05, 0.0), ("phai_0.05", 0.0, -0.05, 0.0),
        ("quay_trai_0.5", 0.0, 0.0, 0.5), ("quay_phai_0.5", 0.0, 0.0, -0.5),
        ("cheo_trai", 0.10, 0.05, 0.0), ("cheo_phai", 0.10, -0.05, 0.0)]


def dirs_suite(out_dir, seconds=10.0, episodes=10, workers=None, prefixes=("ttcs_residual", "ttcs_omni"),
               fname="dirs_episodes.csv"):
    """Mỗi bộ điều khiển (dáng đi gốc + các lượt <prefix>_{nodr,dr}_sK<suffix> đã có) × 10 hướng DIRS × `episodes` lượt,
    môi trường danh nghĩa -> <out_dir>/dirs_episodes.csv. Tên bộ điều khiển: <prefix bỏ 'ttcs_'>_<nodr|dr>_sK."""
    from multiprocessing import get_context
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    suffix = os.environ.get("TNQ_RUN_SUFFIX", "")
    ctrls = [("gait", "gait", None)]
    for pf in prefixes:
        for v in ("nodr", "dr"):
            for s in (0, 1, 2):
                run = ROOT / "runs" / f"{pf}_{v}_s{s}{suffix}"
                if (run / "final_model.zip").exists():
                    ctrls.append((f"{pf.replace('ttcs_', '')}_{v}_s{s}", f"{pf.replace('ttcs_', '')}_{v}", str(run)))
    jobs = [(n, run, vx, k, seconds, None, None, None, f"dir_{d}", vy, wz) for n, g, run in ctrls
            for d, vx, vy, wz in DIRS for k in range(episodes)]
    print(f"dirs: {len(ctrls)} bộ điều khiển {[c[0] for c in ctrls]}, {len(jobs)} lượt", flush=True)
    rows = []
    with get_context("forkserver").Pool(workers or os.cpu_count()) as pool:
        for r in pool.imap_unordered(_job, jobs, chunksize=2):
            r["group"] = next(g for n, g, _ in ctrls if n == r["controller"])
            rows.append(r)
    rows.sort(key=lambda r: (r["controller"], r["part"], r["seed"]))
    write_csv(out / fname, rows)
    print("->", out / fname)
    return rows


def stress_suite(out_dir, seconds=10.0, episodes=20, workers=None):
    """Bổ sung 11/12/2026: vx 0.05/0.10/0.15 × `episodes` lượt, môi trường danh nghĩa NHƯNG bật đẩy + nhiễu IMU + trễ
    (đúng các nhiễu đã dùng khi huấn luyện DR) -> results/eval_suite/stress_episodes.csv."""
    from multiprocessing import get_context
    out = Path(out_dir)
    ctrls = suite_controllers()
    jobs = [(n, run, vx, k, seconds, None, None, None, "stress") for n, g, run in ctrls for vx in SUITE_SPEEDS
            for k in range(episodes)]
    rows = []
    with get_context("forkserver").Pool(workers or os.cpu_count()) as pool:
        for r in pool.imap_unordered(_job, jobs, chunksize=4):
            r["group"] = next(g for n, g, _ in ctrls if n == r["controller"])
            rows.append(r)
    rows.sort(key=lambda r: (r["controller"], r["vx_cmd"], r["seed"]))
    write_csv(out / "stress_episodes.csv", rows)
    print("->", out / "stress_episodes.csv")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run", nargs="?", default=None)
    ap.add_argument("--gait-only", action="store_true")
    ap.add_argument("--vx", type=float, default=0.2)
    ap.add_argument("--seconds", type=float, default=10.0)
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--episodes", type=int, default=1, help="số lượt (seed 0..N-1) mỗi vận tốc")
    ap.add_argument("--mass", type=float, default=None, help="hệ số nhân khối lượng mọi khâu (vd 1.2)")
    ap.add_argument("--friction", type=float, default=None, help="hệ số ma sát chân–nền (vd 0.3)")
    ap.add_argument("--payload", type=float, default=None, help="tải trên lưng (kg)")
    ap.add_argument("--trace", action="store_true", help="lưu chuỗi góc khớp/mô-men của lượt seed 0 -> results/trace_*.npz")
    ap.add_argument("--out", default=None, help="đường dẫn CSV kết quả (mặc định results/eval_<tag>.csv)")
    ap.add_argument("--suite", action="store_true", help="bộ đánh giá đầy đủ -> results/eval_suite/suite_episodes.csv")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--stress", action="store_true", help="bộ đánh giá có đẩy + nhiễu IMU + trễ -> results/eval_suite/stress_episodes.csv")
    # --- 16/12/2026 (v2.3) ---
    ap.add_argument("--vy", type=float, default=0.0, help="lệnh đi ngang (m/s, dương = trái)")
    ap.add_argument("--wz", type=float, default=0.0, help="lệnh quay (rad/s, dương = trái)")
    ap.add_argument("--dirs", action="store_true", help="chạy 10 hướng chuẩn DIRS (tiến/lùi/ngang/quay/chéo)")
    ap.add_argument("--dirs-suite", action="store_true", help="mọi bộ điều khiển × 10 hướng -> <suite-dir>/dirs_episodes.csv")
    ap.add_argument("--suite-dir", default=None, help="thư mục kết quả --suite/--stress/--dirs-suite (mặc định results/eval_suite)")
    ap.add_argument("--run-suffix", default=None, help="hậu tố tên run, vd _v23 (đặt biến TNQ_RUN_SUFFIX)")
    ap.add_argument("--loads", default=None, help="danh sách tải (kg) cho --suite, vd 0,0.2,0.3,0.4,0.5,0.6,0.8,1.0,1.2")
    ap.add_argument("--out-dir", default=None, help="thư mục ghi video/trace/CSV mặc định (mặc định results/)")
    ap.add_argument("--tag-suffix", default="", help="thêm vào tên file video/trace/CSV, vd _v23")
    a = ap.parse_args()
    if a.run_suffix is not None:
        os.environ["TNQ_RUN_SUFFIX"] = a.run_suffix
    if a.loads:
        global SUITE_LOAD
        SUITE_LOAD = [float(x) for x in a.loads.split(",")]
    sdir = Path(a.suite_dir) if a.suite_dir else ROOT / "results" / "eval_suite"
    if a.suite:
        suite(sdir, seconds=a.seconds, workers=a.workers)
        return
    if a.stress:
        stress_suite(sdir, seconds=a.seconds, workers=a.workers)
        return
    if a.dirs_suite:
        dirs_suite(sdir, seconds=a.seconds, episodes=a.episodes if a.episodes > 1 else 10, workers=a.workers)
        return
    policy = None if a.gait_only else load_policy(a.run)
    tag = "gait" if policy is None else Path(a.run).stem if Path(a.run).suffix else Path(a.run).name
    out = Path(a.out_dir) if a.out_dir else ROOT / "results"
    out.mkdir(parents=True, exist_ok=True)
    tag = tag + a.tag_suffix if a.tag_suffix and not tag.endswith(a.tag_suffix) else tag
    if a.dirs:
        cmds = [(d, vx, vy, wz) for d, vx, vy, wz in DIRS]
    elif a.sweep:
        cmds = [(None, v, 0.0, 0.0) for v in [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3]]
    else:
        cmds = [(None, a.vx, a.vy, a.wz)]
    ecfg = make_ecfg(a.mass, a.friction, a.payload)
    rows = []
    for dname, v, vy, wz in cmds:
        lab = dname or (f"vx{v:.2f}" + (f"_vy{vy:.2f}" if vy else "") + (f"_wz{wz:.2f}" if wz else ""))
        for k in range(a.episodes):
            vid = str(out / f"{tag}_{lab}.mp4") if a.video and k == 0 else None
            trc = str(out / f"trace_{tag}_{lab}.npz") if a.trace and k == 0 else None
            res = rollout(policy, v, a.seconds, seed=k, video=vid, ecfg=ecfg, trace=trc, vy=vy, wz=wz)
            if dname:
                res = dict(direction=dname, **res)
            rows.append(res)
            print(" ".join(f"{kk}={vv:.3f}" if isinstance(vv, float) else f"{kk}={vv}" for kk, vv in res.items()))
            if vid:
                print("  video ->", vid)
            if trc:
                print("  trace ->", trc)
    dest = Path(a.out) if a.out else out / (f"eval_{tag}_dirs.csv" if a.dirs else f"eval_{tag}.csv")
    write_csv(dest, rows)
    print("Bảng số liệu ->", dest)


if __name__ == "__main__":
    main()
