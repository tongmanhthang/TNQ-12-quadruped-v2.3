"""Vẽ đồ thị phần thưởng (reward) theo số bước huấn luyện từ runs/<tên>/monitor.csv.

  python scripts/plot_training.py runs/residual_s0 [runs/residual_dr_s0 ...]
Ảnh lưu ở results/reward_curve_<tên>.png. (Đồ thị 3 seed cho báo cáo: scripts/plot_results.py.)
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def load(run):
    f = Path(run) / "monitor.csv"
    data = np.genfromtxt(f, delimiter=",", skip_header=2)   # r, l, t
    r, l = data[:, 0], data[:, 1]
    return np.cumsum(l), r, l


def smooth(y, k=50):
    k = max(1, min(k, len(y) // 5 or 1))
    return np.convolve(y, np.ones(k) / k, mode="valid")


def main():
    runs = sys.argv[1:] or sorted(str(p) for p in (ROOT / "runs").iterdir() if (p / "monitor.csv").exists())
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for run in runs:
        steps, r, l = load(run)
        name = Path(run).name
        ax[0].plot(steps[len(steps) - len(smooth(r)):], smooth(r), label=name)
        ax[1].plot(steps[len(steps) - len(smooth(l)):], smooth(l) * 0.02, label=name)
    ax[0].set(xlabel="Số bước mô phỏng", ylabel="Tổng phần thưởng / episode", title="Đường cong phần thưởng")
    ax[1].set(xlabel="Số bước mô phỏng", ylabel="Thời gian sống (s)", title="Độ dài episode (tối đa 20 s)")
    for a in ax:
        a.grid(alpha=0.3)
        a.legend(fontsize=8)
    fig.tight_layout()
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    fname = f"reward_curve_{Path(runs[0]).name}.png" if len(runs) == 1 else "reward_curve.png"
    fig.savefig(out / fname, dpi=150)
    print("->", out / fname)


if __name__ == "__main__":
    main()
