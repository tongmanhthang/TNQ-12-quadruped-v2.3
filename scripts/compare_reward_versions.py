"""So sánh phần thưởng v1 và v2 (D-042) bằng cùng một phép đánh giá - 11/12/2026.

  python scripts/compare_reward_versions.py [--ckpt]

Đọc:
  results/reward_v1_v2/eval_{gait,v1_dr_s0,v2_dr_s0}_vx{0.05,0.10,0.15}.csv   (evaluate.py --episodes 10, seed 0..9)
  runs/ttcs_residual_dr_s0.log, runs/ttcs_rv2_residual_dr_s0.log            (explained_variance từ log PPO)
  runs/<run>/monitor.csv                                                     (đường reward)
--ckpt: đánh giá thêm các checkpoint (lệnh 0.15 m/s, 10 lượt) -> đường "tỉ lệ thành công theo số bước" cho 2 bản.
Xuất results/reward_v1_v2/{compare_summary.csv, compare_v1_v2.png, ckpt_success.csv}.
Thành công = không ngã, |v_fwd − v_lệnh| ≤ 0.03 m/s, |lệch ngang| ≤ 0.25 m sau 10 s.
"""
from __future__ import annotations

import csv
import os
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "results" / "reward_v1_v2"
RUNS = {"v1_dr_s0": "ttcs_residual_dr_s0", "v2_dr_s0": "ttcs_rv2_residual_dr_s0"}
COL = {"gait": "#257de0", "v1_dr_s0": "#f47230", "v2_dr_s0": "#00b894"}
LBL = {"gait": "Dáng đi gốc", "v1_dr_s0": "PPO+DR, reward v1", "v2_dr_s0": "PPO+DR, reward v2"}
SPEEDS = ["0.05", "0.10", "0.15"]


def success(r):
    return (str(r["fell"]) == "False") and abs(float(r["v_fwd"]) - float(r["vx_cmd"])) <= 0.03 and abs(float(r["lateral"])) <= 0.25


def ev_from_log(log, last=20):
    vals = [float(m.group(1)) for m in re.finditer(r"explained_variance\s*\|\s*([-\d.e+]+)", Path(log).read_text())]
    return (float(np.mean(vals[-last:])) if vals else float("nan")), vals


def ckpt_curve():
    import evaluate as E
    from multiprocessing import get_context
    rows = []
    jobs = []
    for tag, run in RUNS.items():
        for z in sorted((ROOT / "runs" / run / "ckpt").glob("ppo_*_steps.zip"), key=lambda p: int(p.stem.split("_")[1])):
            st = int(z.stem.split("_")[1])
            kk = round(st / 600_000)
            if kk < 1 or abs(st - kk * 600_000) > 20_000:     # chỉ lấy checkpoint gần 0.6/1.2/1.8/2.4/3.0 triệu bước
                continue
            for k in range(10):
                jobs.append((tag, str(z), st, k))
    with get_context("forkserver").Pool(os.cpu_count()) as pool:
        for tag, st, k, res in pool.imap_unordered(_ck, jobs):
            rows.append(dict(tag=tag, steps=st, **res))
    with open(OUT / "ckpt_success.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["tag"], r["steps"], r["seed"])))
    return rows


def _ck(job):
    import torch
    torch.set_num_threads(1)
    import evaluate as E
    tag, z, st, k = job
    res = E.rollout(E.load_policy(z), 0.15, 10.0, seed=k)
    return tag, st, k, res


def main():
    rows = []
    for tag in ("gait", "v1_dr_s0", "v2_dr_s0"):
        for v in SPEEDS:
            f = OUT / f"eval_{tag}_vx{v}.csv"
            if not f.exists():
                continue
            ep = list(csv.DictReader(open(f, encoding="utf-8")))
            rows.append(dict(controller=tag, vx_cmd=float(v), n=len(ep),
                             success=np.mean([success(r) for r in ep]),
                             falls=sum(r["fell"] == "True" for r in ep),
                             v_fwd=np.mean([float(r["v_fwd"]) for r in ep]),
                             abs_lateral=np.mean([abs(float(r["lateral"])) for r in ep]),
                             tau_sat=np.mean([float(r["tau_sat"]) for r in ep]),
                             tau_rms=np.mean([float(r["tau_rms"]) for r in ep])))
    for tag, run in RUNS.items():
        log = ROOT / "runs" / f"{run}.log"
        if log.exists():
            ev, _ = ev_from_log(log)
            for r in rows:
                if r["controller"] == tag:
                    r["explained_variance_last20"] = ev
    keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with open(OUT / "compare_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print("->", OUT / "compare_summary.csv")
    for r in rows:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})

    ck = ckpt_curve() if "--ckpt" in sys.argv else (
        list(csv.DictReader(open(OUT / "ckpt_success.csv", encoding="utf-8"))) if (OUT / "ckpt_success.csv").exists() else [])
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    for tag, run in RUNS.items():
        mon = ROOT / "runs" / run / "monitor.csv"
        d = np.genfromtxt(mon, delimiter=",", skip_header=2) if mon.exists() and mon.stat().st_size > 80 else None
        if d is not None and d.ndim == 2 and len(d) > 40:
            st, r = np.cumsum(d[:, 1]), d[:, 0]
            k = 30
            ax[0].plot(st[k - 1:] / 1e6, np.convolve(r, np.ones(k) / k, "valid"), color=COL[tag], label=LBL[tag])
            _, evs = ev_from_log(ROOT / "runs" / f"{run}.log")
            ax[1].plot(np.linspace(0, 3, len(evs)), evs, color=COL[tag], label=LBL[tag])
        if ck:
            cs = sorted({int(r["steps"]) for r in ck if r["tag"] == tag})
            ax[2].plot([c / 1e6 for c in cs],
                       [100 * np.mean([success(r) for r in ck if r["tag"] == tag and int(r["steps"]) == c]) for c in cs],
                       "o-", color=COL[tag], ms=4, label=LBL[tag])
    ax[0].set(xlabel="Số bước (triệu)", ylabel="Phần thưởng / episode",
              title="Đường reward (thang khác nhau giữa v1 và v2)")
    ax[1].set(xlabel="Số bước (triệu)", ylabel="explained_variance", title="Critic giải thích return", ylim=(-0.1, 1))
    ax[2].set(xlabel="Số bước (triệu)", ylabel="Lượt thành công (%)", ylim=(-5, 105),
              title="Thành công ở 0.15 m/s theo checkpoint\n(10 lượt mỗi điểm)")
    for a in ax:
        a.grid(lw=0.5, color="#e7e7e7")
        a.spines[["top", "right"]].set_visible(False)
        a.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "compare_v1_v2.png", dpi=200)
    print("->", OUT / "compare_v1_v2.png")


if __name__ == "__main__":
    main()
