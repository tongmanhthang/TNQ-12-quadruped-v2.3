"""Hình cho LỆNH CHUẨN TTCS (17/12/2026) -> results/v2_3opt/fig/*.png (300 dpi, nhãn tiếng Việt có đơn vị).

  H-28 reward_curve_3M_6M.png   đường cong phần thưởng 3 seed đi thẳng DR, 0 → 3M (_v23) → 6M (_v23opt)
  H-29 success_3M_vs_6M.png     tỉ lệ đạt chuẩn theo vận tốc, 3M vs 6M (KTC 95 % Wilson), bộ đánh giá B4
  H-30 reward_leika_vs_v1.png   hàm thưởng gốc Leika vs v1 (TNQ-12, DR, seed 0, 3M): đạt chuẩn, bão hoà, độ dài lượt
  H-31 sat_gait_vs_ppo.png      tỉ lệ bão hoà servo: dáng đi gốc vs PPO 3M / 6M theo vận tốc
  H-32 v22_vs_v23.png           v2.2 vs v2.3: đạt chuẩn và bão hoà ở 3 vận tốc (bộ đánh giá chính 11/12 và 17/12)
Mỗi hình bỏ qua nếu thiếu dữ liệu (in ra "bỏ qua").
"""
from __future__ import annotations

import csv
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "results" / "v2_3opt" / "fig"
EVAL = Path(os.environ.get("TNQ_OPT_EVAL_DIR", ROOT / "results" / "v2_3opt" / "eval"))
FIG = Path(os.environ.get("TNQ_OPT_FIG_DIR", FIG))
INK2 = "#666666"
C = {"gait": "#257de0", "3M": "#00b894", "6M": "#0b6e4f", "leika": "#e17055", "v1": "#00b894", "nodr": "#f47230", "dr": "#00b894"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300})


def rd(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def monitor(run: Path, offset=0):
    p = run / "monitor.csv"
    if not p.exists():
        return None
    with open(p, encoding="utf-8") as f:
        f.readline()
        rows = list(csv.DictReader(f))
    t = np.array([float(r["t"]) for r in rows]); o = np.argsort(t)
    r = np.array([float(r_["r"]) for r_ in rows])[o]; l = np.array([float(r_["l"]) for r_ in rows])[o]
    return offset + np.cumsum(l), r, l


def smooth(y, n=50):
    if len(y) < n:
        return y
    return np.convolve(y, np.ones(n) / n, mode="valid")


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)
    print("->", FIG / name)


def h28():
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    ok = False
    for s in range(3):
        a = ax[s]
        for run, off, col, lab in ((f"ttcs_residual_dr_s{s}_v23", 0, C["3M"], "0 → 3M (_v23)"),
                                   (f"ttcs_residual_dr_s{s}_v23opt", 3_000_000, C["6M"], "3M → 6M (huấn luyện tiếp)")):
            m = monitor(ROOT / "runs" / run, off)
            if m is None or len(m[1]) < 60:
                continue
            x, r, _ = m
            ok = True
            a.plot(x[49:] / 1e6, smooth(r), color=col, lw=1.2, label=lab)
        a.axvline(3, color="#c2c2c2", ls="--", lw=0.8)
        a.set_title(f"seed {s}"); a.set_xlabel("Số bước huấn luyện (triệu)"); a.grid(alpha=0.3)
    ax[0].set_ylabel("Phần thưởng mỗi lượt (TB trượt 50 lượt)")
    ax[0].legend(fontsize=7, frameon=False, loc="lower right")
    fig.suptitle("Đường cong phần thưởng — đi thẳng có DR, TNQ-12 v2.3 (lượt 20 s = 1 000 bước)", fontsize=10, y=1.06)
    save(fig, "reward_curve_3M_6M.png") if ok else print("bỏ qua H-28")


def summ():
    p = EVAL / "summary.csv"
    return rd(p) if p.exists() else None


def pooled(S, prefix, part):
    sel = [r for r in S if r["controller"].startswith(prefix) and r["part"] == part]
    k = sum(int(r["succ_k"]) for r in sel); n = sum(int(r["n"]) for r in sel)
    if n == 0:
        return None
    from plot_results import wilson
    lo, hi = wilson(k, n)
    return k / n, lo, hi, float(np.mean([float(r["tau_sat"]) for r in sel])), n


def h29_31():
    S = summ()
    if not S:
        print("bỏ qua H-29, H-31"); return
    import sys; sys.path.insert(0, str(ROOT / "scripts"))
    v = [0.05, 0.10, 0.15]
    groups = [("gait", "Dáng đi gốc", C["gait"]), ("dr_s", "PPO 3M (3 seed)", C["3M"]), ("dr_s", "PPO 6M (3 seed)", C["6M"])]
    fig, ax = plt.subplots(figsize=(6.2, 3.4)); w = 0.26
    fig2, ax2 = plt.subplots(figsize=(6.2, 3.4))
    for j, (pre, lab, col) in enumerate(groups):
        ys, lo, hi, sat = [], [], [], []
        for vx in v:
            S2 = [r for r in S if (pre == "gait" and r["controller"] == "gait") or
                  (pre != "gait" and r["controller"].startswith(pre) and r["controller"].endswith(lab.split()[1]))]
            p = pooled(S2, "", f"main_{vx:.2f}")
            if p is None:
                ys.append(np.nan); lo.append(np.nan); hi.append(np.nan); sat.append(np.nan); continue
            ys.append(100 * p[0]); lo.append(100 * p[1]); hi.append(100 * p[2]); sat.append(p[3])
        x = np.arange(3) + (j - 1) * w
        ys, lo, hi = map(np.array, (ys, lo, hi))
        ax.bar(x, ys, w, color=col, label=lab)
        ax.errorbar(x, ys, yerr=[np.clip(ys - lo, 0, None), np.clip(hi - ys, 0, None)], fmt="none", ecolor="#333", lw=0.8, capsize=2)
        ax2.bar(x, sat, w, color=col, label=lab)
    for a, yl in ((ax, "Tỉ lệ đạt chuẩn (%)"), (ax2, "Tỉ lệ bão hoà servo TB (%)")):
        a.set_xticks(range(3)); a.set_xticklabels([f"{x:.2f}" for x in v]); a.set_xlabel("Vận tốc lệnh (m/s)")
        a.set_ylabel(yl); a.legend(fontsize=7, frameon=False); a.grid(axis="y", alpha=0.3)
    ax.set_ylim(0, 105)
    ax.set_title("Đi thẳng nền phẳng, 10 lượt × 10 s (seed đánh giá 5000–5009); vạch = KTC 95 %", fontsize=8)
    ax2.set_title("Bão hoà = % thời gian có ít nhất 1 servo chạm giới hạn mô-men", fontsize=8)
    save(fig, "success_3M_vs_6M.png"); save(fig2, "sat_gait_vs_ppo.png")


def h30():
    S = summ()
    if not S or not any(r["controller"].startswith("leikarew") for r in S):
        print("bỏ qua H-30"); return
    v = [0.05, 0.10, 0.15]; w = 0.35
    lk = sorted({r["controller"] for r in S if r["controller"].startswith("leikarew")})
    seeds = [c.split("_s")[-1] for c in lk]
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.2))
    for j, (names, lab, col) in enumerate((([f"dr_s{k}_3M" for k in seeds], "Hàm thưởng v1 (TNQ-12)", C["v1"]),
                                          (lk, "Hàm thưởng gốc Leika", C["leika"]))):
        ys, lo, hi, sat = [], [], [], []
        for x in v:
            p = pooled([r for r in S if r["controller"] in names], "", f"main_{x:.2f}")
            ys.append(100 * p[0]); lo.append(100 * p[1]); hi.append(100 * p[2]); sat.append(p[3])
        ys, lo, hi = map(np.array, (ys, lo, hi))
        xx = np.arange(3) + (j - 0.5) * w
        ax[0].bar(xx, ys, w, color=col, label=lab)
        ax[0].errorbar(xx, ys, yerr=[np.clip(ys - lo, 0, None), np.clip(hi - ys, 0, None)], fmt="none", ecolor="#333", lw=0.8, capsize=2)
        ax[1].bar(xx, sat, w, color=col, label=lab)
    for a, yl in ((ax[0], "Tỉ lệ đạt chuẩn (%)"), (ax[1], "Bão hoà servo TB (%)")):
        a.set_xticks(range(3)); a.set_xticklabels([f"{x:.2f}" for x in v]); a.set_xlabel("Vận tốc lệnh (m/s)")
        a.set_ylabel(yl); a.grid(axis="y", alpha=0.3)
    ax[0].legend(fontsize=7, frameon=False, loc="lower left"); ax[0].set_ylim(0, 105)
    for j, (names, lab, col) in enumerate((([f"dr_s{k}_3M" for k in seeds], "v1", C["v1"]), (lk, "Leika", C["leika"]))):
        lat = [float(np.mean([float(r["lateral_abs"]) for r in S if r["controller"] in names and r["part"] == f"main_{x:.2f}"]))
               for x in v]
        ax[2].bar(np.arange(3) + (j - 0.5) * w, lat, w, color=col, label=lab)
    ax[2].set_xticks(range(3)); ax[2].set_xticklabels([f"{x:.2f}" for x in v]); ax[2].set_xlabel("Vận tốc lệnh (m/s)")
    ax[2].set_ylabel("Lệch ngang TB sau 10 s (m)"); ax[2].axhline(0.25, color="#999", ls="--", lw=0.8)
    ax[2].legend(fontsize=7, frameon=False); ax[2].grid(axis="y", alpha=0.3)
    fig.suptitle(f"Hàm thưởng gốc Leika vs v1 — TNQ-12 v2.3, có DR, 3M bước, seed {', '.join(seeds)} "
                 "(10 lượt × 10 s mỗi seed, seed đánh giá 5000–5009)", fontsize=9.5)
    fig.text(0.01, -0.04, "Giá trị phần thưởng hai hàm khác thang nên không vẽ chồng; so bằng chỉ số đánh giá chung. "
             "Vạch = KTC 95 % Wilson (gộp các seed); nét đứt = ngưỡng lệch ngang 0.25 m của tiêu chí đạt chuẩn.", fontsize=7, color=INK2)
    save(fig, "reward_leika_vs_v1.png")


def h32():
    p22, p23 = ROOT / "results/eval_suite/main_summary.csv", ROOT / "results/v2_3/eval_suite/main_summary.csv"
    if not (p22.exists() and p23.exists()):
        print("bỏ qua H-32"); return
    A, B = rd(p22), rd(p23)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
    v = [0.05, 0.10, 0.15]; w = 0.13; j = 0
    for ver, D, hatch in (("v2.2", A, ""), ("v2.3", B, "//")):
        for g, lab in (("gait", "gốc"), ("nodr", "PPO không DR"), ("dr", "PPO DR")):
            sel = {round(float(r["vx_cmd"]), 2): r for r in D if r["group"] == g}
            ys = [100 * float(sel[x]["success_pooled"]) for x in v]
            lo = [100 * float(sel[x]["success_ci_lo"]) for x in v]; hi = [100 * float(sel[x]["success_ci_hi"]) for x in v]
            sat = [float(sel[x]["tau_sat"]) for x in v]
            x = np.arange(3) + (j - 2.5) * w
            ys, lo, hi = map(np.array, (ys, lo, hi))
            ax[0].bar(x, ys, w, color=C[g], hatch=hatch, edgecolor="white", label=f"{ver} {lab}")
            ax[0].errorbar(x, ys, yerr=[np.clip(ys - lo, 0, None), np.clip(hi - ys, 0, None)], fmt="none", ecolor="#333", lw=0.6, capsize=1.5)
            ax[1].bar(x, sat, w, color=C[g], hatch=hatch, edgecolor="white", label=f"{ver} {lab}")
            j += 1
    for a, yl in ((ax[0], "Tỉ lệ đạt chuẩn (%)"), (ax[1], "Bão hoà servo TB (%)")):
        a.set_xticks(range(3)); a.set_xticklabels([f"{x:.2f}" for x in v]); a.set_xlabel("Vận tốc lệnh (m/s)")
        a.set_ylabel(yl); a.grid(axis="y", alpha=0.3)
    ax[0].set_ylim(0, 105); ax[1].set_ylim(0, ax[1].get_ylim()[1] * 1.4); ax[1].legend(fontsize=6.5, frameon=False, ncol=2)
    fig.suptitle("CAD v2.2 (11/12, 2.719 kg) vs v2.3 (17/12, 2.861 kg, gối vòng kín) — bộ đánh giá chính (gốc 10 lượt, PPO 10 lượt × 3 seed)",
                 fontsize=10)
    fig.text(0.01, -0.04, "Gạch chéo = v2.3. Seed đánh giá 0–9 (bộ chính cũ). Vạch = KTC 95 % Wilson.", fontsize=7, color=INK2)
    save(fig, "v22_vs_v23.png")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    h28(); h29_31(); h30(); h32()
