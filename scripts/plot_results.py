"""Tổng hợp + vẽ kết quả cho báo cáo TTCS / bài báo đề tài 2 (11/12/2026).

  python scripts/plot_results.py [--select] # --select: chép policy tốt nhất vào policies/; đọc runs/ttcs_residual_{dr,nodr}_s*/monitor.csv và results/eval_suite/suite_episodes.csv

Xuất vào results/eval_suite/:
  reward_curve_3seed.png        : phần thưởng / episode theo số bước, trung bình ± độ lệch chuẩn 3 seed (có DR vs không DR)
  main_summary.csv              : bảng so sánh gốc / RL không DR / RL có DR ở vx 0.05/0.10/0.15 (10 lượt mỗi mức)
  robust_1d_summary.csv, robust_1d.png : tỉ lệ không ngã + vận tốc thực khi đổi riêng khối lượng / ma sát / tải
  heatmap_fric_load.png, heatmap_mass_load.png (+ _summary.csv) : tỉ lệ không ngã trên lưới 2 yếu tố
  summary_vx0.15.png            : hình tổng hợp 3 bộ điều khiển × (thành công, bão hoà servo, |lệch ngang|) ở 0.15 m/s
  (các bảng *_summary.csv có thêm succ_k, success_pooled, success_ci_lo/hi = KTC 95 % Wilson trên các lượt gộp)
  joint_trace_vx0.15.png        : góc khớp + mô-men chân trước trái, dáng đi gốc vs RL (cần results/trace_*.npz)
Tiêu chí "thành công" của một lượt (đặt 11/12/2026, trước khi xem kết quả RL): không ngã VÀ |v_fwd − v_lệnh| ≤ 0.03 m/s
VÀ |lệch ngang| ≤ 0.25 m sau 10 s. (Dáng đi gốc gần như không bao giờ ngã trên lưới, nên chỉ đếm ngã thì không phân biệt được.)
Quy ước thống kê: nhóm RL = trung bình của 3 seed (mỗi seed lấy trung bình các lượt), ± độ lệch chuẩn giữa các seed.
Nhóm gốc (không RL) chỉ có 1 bộ điều khiển -> ± là độ lệch chuẩn giữa các lượt.
"""
from __future__ import annotations

import csv
import os
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("TNQ_EVAL_DIR", ROOT / "results" / "eval_suite"))   # v2.3: results/v2_3/eval_suite (16/12)
PREFIX = os.environ.get("TNQ_RUN_PREFIX", "ttcs_residual")   # ttcs_residual = reward v1, ttcs_rv2_residual = reward v2
SUFFIX = os.environ.get("TNQ_RUN_SUFFIX", "")                # "_v23" cho các lượt huấn luyện trên CAD v2.3 (16/12)
TRACE_DIR = Path(os.environ.get("TNQ_TRACE_DIR", ROOT / "results"))
# bảng màu phân loại kiểm định sẵn (dataviz reference palette, thứ tự cố định): gốc, RL không DR, RL có DR
COL = {"gait": "#257de0", "nodr": "#f47230", "dr": "#00b894"}
LBL = {"gait": "Dáng đi gốc (không RL)", "nodr": "PPO residual, không DR", "dr": "PPO residual, có DR"}
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.titlesize": 10, "axes.titlecolor": INK, "grid.color": GRID,
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2})
SUCC_V, SUCC_LAT = 0.03, 0.25
Z95 = 1.959964


def wilson(k, n, z=Z95):
    """Khoảng tin cậy 95 % Wilson cho tỉ lệ k/n (Wilson 1927). Trả (lo, hi)."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return float(max(0.0, c - h)), float(min(1.0, c + h))
NUM = ["success", "v_mean", "v_fwd", "v_err", "lateral", "roll_rms", "pitch_rms", "tau_sat", "tau_max", "tau_p99", "tau_rms",
       "tau_knee_rms", "t_alive"]


# ------------------------------------------------------------ đường cong phần thưởng
def monitor(run):
    d = np.genfromtxt(Path(run) / "monitor.csv", delimiter=",", skip_header=2)
    return np.cumsum(d[:, 1]), d[:, 0], d[:, 1]


def reward_curves():
    # Log huấn luyện (runs/) không có trong Git: trên bản clone mới thì bỏ qua, giữ hình đã có.
    if not any((ROOT / "runs" / f"{PREFIX}_{g}_s{s}{SUFFIX}" / "monitor.csv").exists()
               for g in ("nodr", "dr") for s in (0, 1, 2)):
        print("bỏ qua reward_curve_3seed.png: không có runs/*/monitor.csv (huấn luyện lại trước)")
        return
    grid = np.linspace(50_000, 3_000_000, 120)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for g in ("nodr", "dr"):
        R, L = [], []
        for s in (0, 1, 2):
            run = ROOT / "runs" / f"{PREFIX}_{g}_s{s}{SUFFIX}"
            if not (run / "monitor.csv").exists():
                continue
            st, r, l = monitor(run)
            k = 30
            rs = np.convolve(r, np.ones(k) / k, mode="valid")
            ls = np.convolve(l, np.ones(k) / k, mode="valid")
            x = st[k - 1:]
            R.append(np.interp(grid, x, rs, left=np.nan, right=np.nan))
            L.append(np.interp(grid, x, ls * 0.02, left=np.nan, right=np.nan))
        if not R:
            continue
        for a, Y in zip(ax, (np.array(R), np.array(L))):
            with np.errstate(all="ignore"):
                import warnings
                warnings.simplefilter("ignore", RuntimeWarning)
                m, sd = np.nanmean(Y, 0), np.nanstd(Y, 0)
            a.plot(grid / 1e6, m, color=COL[g], label=f"{LBL[g]} ({len(Y)} seed)")
            a.fill_between(grid / 1e6, m - sd, m + sd, color=COL[g], alpha=0.2, lw=0)
    ax[0].set(xlabel="Số bước huấn luyện (triệu)", ylabel="Phần thưởng / episode (20 s)",
              title="Phần thưởng huấn luyện: trung bình ± độ lệch chuẩn 3 seed")
    ax[1].set(xlabel="Số bước huấn luyện (triệu)", ylabel="Thời gian sống (s, tối đa 20)",
              title="Độ dài episode", ylim=(0, 21))
    for a in ax:
        a.grid(alpha=1, lw=0.5)
        a.legend(fontsize=8, frameon=False)
    fig.text(0.01, 0.01, "Lưu ý: nhóm có DR được tính thưởng trong môi trường ngẫu nhiên hoá (khó hơn) — "
             "không so sánh trực tiếp độ cao 2 đường; so sánh độ vững ở bảng đánh giá.", fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "reward_curve_3seed.png", dpi=200)
    plt.close(fig)
    print("->", OUT / "reward_curve_3seed.png")


# ------------------------------------------------------------ bảng tổng hợp
def load_rows():
    rows = list(csv.DictReader(open(OUT / "suite_episodes.csv", encoding="utf-8")))
    for r in rows:
        for k in [m for m in NUM if m != "success"] + ["vx_cmd"]:
            r[k] = float(r[k])
        r["fell"] = r["fell"] == "True"
        r["success"] = float((not r["fell"]) and abs(r["v_fwd"] - r["vx_cmd"]) <= SUCC_V and abs(r["lateral"]) <= SUCC_LAT)
        for k in ("mass", "friction", "payload"):
            r[k] = None if r[k] in ("", "None") else float(r[k])
    return rows


def summarize(rows, keyf):
    """Gom theo (nhóm, khoá). RL: TB của các seed (mỗi seed = TB các lượt) ± SD giữa seed."""
    per = defaultdict(list)
    for r in rows:
        per[(r["group"], keyf(r), r["controller"])].append(r)
    agg = defaultdict(list)
    for (g, k, c), rs in per.items():
        agg[(g, k)].append(rs)
    out = []
    for (g, k), lists in sorted(agg.items(), key=lambda t: (list(COL).index(t[0][0]), t[0][1])):
        row = {"group": g, "key": k, "n_ctrl": len(lists), "n_ep": sum(len(x) for x in lists),
               "falls": sum(r["fell"] for x in lists for r in x)}
        row["no_fall_rate"] = 1 - row["falls"] / row["n_ep"]
        # Wilson 95 % trên toàn bộ lượt gộp (gộp các seed: bỏ qua phương sai giữa seed -> xem thêm success_sd)
        k = int(round(sum(r["success"] for x in lists for r in x)))
        row["succ_k"] = k
        row["success_pooled"] = k / row["n_ep"]
        row["success_ci_lo"], row["success_ci_hi"] = wilson(k, row["n_ep"])
        for m in NUM:
            if g == "gait" or len(lists) == 1:
                vals = np.array([r[m] for r in lists[0]])
            else:
                vals = np.array([np.mean([r[m] for r in x]) for x in lists])
            if m == "lateral":
                vals = np.abs(vals) if g == "gait" or len(lists) == 1 else \
                    np.array([np.mean([abs(r[m]) for r in x]) for x in lists])
            row[m] = float(np.mean(vals))
            row[m + "_sd"] = float(np.std(vals))
        out.append(row)
    return out


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("->", path)


def main_table(rows):
    s = summarize([r for r in rows if r["part"] == "main"], lambda r: r["vx_cmd"])
    for r in s:
        r["vx_cmd"] = r.pop("key")
    write(OUT / "main_summary.csv", s)
    return s


def robust_1d(rows):
    facs = [("mass", "Hệ số khối lượng (×)"), ("friction", "Hệ số ma sát chân–nền"), ("payload", "Tải trên lưng (kg)")]
    allrows = []
    fig, ax = plt.subplots(3, 3, figsize=(11, 7.6), sharey="row")
    for j, (fac, xl) in enumerate(facs):
        s = summarize([r for r in rows if r["part"] == f"robust_{fac}"], lambda r, f=fac: r[f])
        for r in s:
            r["factor"], r["value"] = fac, r.pop("key")
        allrows += s
        for g in COL:
            ss = [r for r in s if r["group"] == g]
            if not ss:
                continue
            x = [r["value"] for r in ss]
            ax[0, j].plot(x, [100 * r["success"] for r in ss], "o-", color=COL[g], ms=4, label=LBL[g])
            ax[0, j].fill_between(x, [100 * r["success_ci_lo"] for r in ss], [100 * r["success_ci_hi"] for r in ss],
                                  color=COL[g], alpha=0.12, lw=0)
            ax[2, j].plot(x, [r["lateral"] for r in ss], "o-", color=COL[g], ms=4)
            y = np.array([r["v_fwd"] for r in ss])
            e = np.array([r["v_fwd_sd"] for r in ss])
            ax[1, j].plot(x, y, "o-", color=COL[g], ms=4)
            ax[1, j].fill_between(x, y - e, y + e, color=COL[g], alpha=0.15, lw=0)
        ax[1, j].axhline(0.15, color=INK2, lw=0.8, ls="--")
        ax[2, j].set_xlabel(xl)
        for a in ax[:, j]:
            a.grid(lw=0.5)
    ax[0, 0].set_ylabel("Lượt thành công (%)")
    ax[1, 0].set_ylabel("Vận tốc thực v_fwd (m/s)")
    ax[2, 0].set_ylabel("|Lệch ngang| sau 10 s (m)")
    ax[0, 0].set_ylim(-5, 105)
    ax[0, 0].legend(fontsize=7, frameon=False, loc="lower left")
    fig.suptitle("Độ vững khi đổi từng yếu tố (lệnh 0.15 m/s, 10 s, 10 lượt/mức; đường nét đứt = lệnh)", fontsize=10)
    fig.text(0.01, 0.005, "Hàng 1: dải mờ = KTC 95 % Wilson (gốc n = 10, RL n = 30 gộp 3 seed); hàng 2: dải mờ = ± SD. "
             "Thành công = không ngã, |v_fwd − 0.15| ≤ 0.03 m/s, |lệch ngang| ≤ 0.25 m.\n"
             "Dải đã huấn luyện (DR): khối lượng 0.85–1.15, ma sát 0.4–1.2, tải 0–0.8 kg; ngoài dải = ngoại suy.",
             fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    fig.savefig(OUT / "robust_1d.png", dpi=200)
    plt.close(fig)
    print("->", OUT / "robust_1d.png")
    write(OUT / "robust_1d_summary.csv", allrows)


def heatmap(rows, part, fy, fx, ylab, xlab, fname):
    sub = [r for r in rows if r["part"] == part]
    s = summarize(sub, lambda r: (r[fy], r[fx]))
    for r in s:
        r[fy], r[fx] = r.pop("key")
    write(OUT / f"{fname}_summary.csv", s)
    ys = sorted({r[fy] for r in s})
    xs = sorted({r[fx] for r in s})
    groups = [g for g in COL if any(r["group"] == g for r in s)]
    blues = matplotlib.colors.LinearSegmentedColormap.from_list("seqblue", ["#f4f9ff", "#84b9f3", "#257de0", "#0e3d7e"])
    specs = [("success", 100, blues, 0, 100, "Lượt thành công (%)", "{:.0f}"),
             ("lateral", 1, blues.reversed(), 0, 1.0, "|Lệch ngang| TB sau 10 s (m)", "{:.2f}")]
    fig, ax = plt.subplots(2, len(groups), figsize=(3.6 * len(groups) + 1.0, 7.2), squeeze=False)
    for row, (met, sc, cmap, lo, hi, cl, fmt) in enumerate(specs):
        for col, g in enumerate(groups):
            a = ax[row, col]
            M = np.full((len(ys), len(xs)), np.nan)
            N = np.zeros((len(ys), len(xs)), int)
            for r in s:
                if r["group"] == g:
                    M[ys.index(r[fy]), xs.index(r[fx])] = sc * r[met]
                    N[ys.index(r[fy]), xs.index(r[fx])] = r["n_ep"]
            im = a.imshow(M, origin="lower", cmap=cmap, vmin=lo, vmax=hi, aspect="auto")
            for i in range(len(ys)):
                for k in range(len(xs)):
                    dark = (M[i, k] - lo) / (hi - lo) > 0.55 if met == "success" else (M[i, k] - lo) / (hi - lo) < 0.45
                    small = N[i, k] <= 5
                    a.text(k, i + (0.13 if small else 0), fmt.format(M[i, k]), ha="center", va="center", fontsize=6,
                           color="#ffffff" if dark else INK)
                    if small:   # ô ít lượt: ghi rõ n để người đọc không hiểu nhầm độ chính xác
                        a.text(k, i - 0.25, f"n={N[i, k]}", ha="center", va="center", fontsize=4.5,
                               color="#ffffff" if dark else INK2, style="italic")
            a.set_xticks(range(len(xs)), [f"{v:g}" for v in xs])
            a.set_yticks(range(len(ys)), [f"{v:g}" for v in ys])
            nset = sorted(set(N[N > 0].tolist()))
            a.set(xlabel=xlab if row == 1 else "",
                  title=(LBL[g] + f"\n(n = {', '.join(map(str, nset))} lượt/ô)") if row == 0 else "")
            a.spines[:].set_visible(False)
            if col == 0:
                a.set_ylabel(ylab)
        cb = fig.colorbar(im, ax=ax[row, :].tolist(), fraction=0.025, pad=0.02)
        cb.set_label(cl, color=INK2)
    fig.suptitle("Độ vững trên lưới 2 yếu tố — lệnh 0.15 m/s, 10 s; 5 lượt/ô cho mỗi bộ điều khiển (RL: gộp 3 seed = 15)\n"
                 "Thành công = không ngã, |v_fwd − 0.15| ≤ 0.03 m/s, |lệch ngang| ≤ 0.25 m. "
                 "Ô ghi \"n=5\": ít lượt, KTC 95 % rộng (vd. 5/5 → 57–100 %)", fontsize=10, y=1.035)
    fig.savefig(OUT / f"{fname}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("->", OUT / f"{fname}.png")


def summary_figure(rows, vx=0.15):
    """Hình tổng hợp cho báo cáo: 3 bộ điều khiển × (thành công, % bão hoà servo, |lệch ngang|) ở lệnh vx, danh nghĩa.
    Cột = giá trị nhóm như main_summary.csv. Thanh lỗi: thành công = KTC 95 % Wilson (gộp lượt);
    tau_sat, |lệch ngang| = ± SD (RL: giữa 3 seed; gốc: giữa 10 lượt). Chấm = từng seed (RL) / từng lượt (gốc)."""
    sub = [r for r in rows if r["part"] == "main" and abs(r["vx_cmd"] - vx) < 1e-9]
    s = {r["group"]: r for r in summarize(sub, lambda r: r["vx_cmd"])}
    groups = [g for g in COL if g in s]
    mets = [("success", 100, "Lượt thành công (%)", "cao hơn = tốt hơn"),
            ("tau_sat", 1, "Thời gian servo bão hoà (%)", "thấp hơn = tốt hơn"),
            ("lateral", 1, "|Lệch ngang| sau 10 s (m)", "thấp hơn = tốt hơn")]
    short = {"gait": "Dáng đi\ngốc", "nodr": "PPO\nkhông DR", "dr": "PPO\ncó DR"}
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.7))
    rng = np.random.default_rng(0)
    for a, (met, sc, yl, hint) in zip(ax, mets):
        for i, g in enumerate(groups):
            r = s[g]
            y = sc * r[met]
            if met == "success":
                err = [[y - 100 * r["success_ci_lo"]], [100 * r["success_ci_hi"] - y]]
            else:
                err = [[min(sc * r[met + "_sd"], y)], [sc * r[met + "_sd"]]]
            a.bar(i, y, 0.62, color=COL[g], yerr=err, capsize=4, error_kw=dict(lw=1, ecolor=INK))
            # điểm riêng: RL = TB từng seed; gốc = từng lượt
            if g == "gait":
                pts = [sc * (abs(x[met]) if met == "lateral" else x[met]) for x in sub if x["group"] == g]
            else:
                byc = defaultdict(list)
                for x in sub:
                    if x["group"] == g:
                        byc[x["controller"]].append(abs(x[met]) if met == "lateral" else x[met])
                pts = [sc * float(np.mean(v)) for v in byc.values()]
            if met != "success" or g != "gait":
                a.scatter(i + rng.uniform(-0.13, 0.13, len(pts)), pts, s=9, color="#ffffff", edgecolor=INK, lw=0.6, zorder=3)
            lab = f"{y:.0f}" if met != "lateral" else f"{y:.2f}"
            if met == "success":
                lab = f"{r['succ_k']}/{r['n_ep']}"
            a.text(i + 0.33, y, lab, ha="left", va="bottom", fontsize=7.5, color=INK)
        a.set_xticks(range(len(groups)), [short[g] for g in groups])
        a.set_ylabel(yl)
        a.set_title(hint, fontsize=8, color=INK2)
        a.grid(axis="y", lw=0.5)
        a.set_axisbelow(True)
        a.set_xlim(-0.6, len(groups) - 0.2)
    ax[0].set_ylim(0, 105)
    fig.suptitle(f"So sánh 3 bộ điều khiển ở lệnh {vx:.2f} m/s (môi trường danh nghĩa, 10 s; gốc 10 lượt, mỗi PPO 3 seed × 10 lượt)",
                 fontsize=10, color=INK, y=0.99)
    fig.text(0.01, 0.01, "Thanh lỗi: thành công = KTC 95 % Wilson trên các lượt gộp; bão hoà và lệch ngang = ± SD "
             "(PPO: giữa 3 seed; gốc: giữa các lượt). Chấm trắng = từng seed (PPO) / từng lượt (gốc). "
             "Thành công = không ngã, |v_fwd − lệnh| ≤ 0.03 m/s, |lệch ngang| ≤ 0.25 m.", fontsize=6.5, color=INK2, wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 0.99))
    f = OUT / f"summary_vx{vx:.2f}.png"
    fig.savefig(f, dpi=220)
    plt.close(fig)
    print("->", f)


def joint_traces():
    files = sorted(TRACE_DIR.glob("trace_*_vx0.15.npz"))
    if not files:
        return
    fig, ax = plt.subplots(3, 1, figsize=(9, 6.4), sharex=True)
    for f, col in zip(files, ("#257de0", "#00b894", "#f47230")):
        d = np.load(f)
        tag = f.stem.replace("trace_", "").replace("_vx0.15", "")
        tag = tag.replace(SUFFIX, "") if SUFFIX else tag
        tag = {"gait": "Dáng đi gốc"}.get(tag, tag.replace("ttcs_residual_", "PPO ").replace("nodr", "không DR").replace("dr", "DR").replace("_s", " seed "))
        m = (d["t"] >= 4) & (d["t"] <= 6)
        t = d["t"][m]
        ax[0].plot(t, d["q"][m, 1], color=col, label=f"{tag}")
        ax[1].plot(t, d["q"][m, 2], color=col)
        ax[2].plot(t, d["tau"][m, 2], color=col)
        if f == files[0]:
            ax[2].plot(t, d["tau_hi"][m, 2], color=INK2, lw=0.8, ls="--", label="giới hạn mô-men servo (theo tốc độ)")
            ax[2].plot(t, d["tau_lo"][m, 2], color=INK2, lw=0.8, ls="--")
    ax[0].set_ylabel("Hip FL (rad)")
    ax[1].set_ylabel("Knee FL (rad)")
    ax[2].set_ylabel("Mô-men knee FL (N·m)")
    ax[2].set_xlabel("Thời gian (s)")
    ax[0].legend(fontsize=8, frameon=False, ncol=3)
    ax[2].legend(fontsize=8, frameon=False, loc="lower right")
    for a in ax:
        a.grid(lw=0.5)
    ax[0].set_title("Góc khớp và mô-men gối chân trước trái, lệnh 0.15 m/s (đoạn 4–6 s, lượt seed 0)")
    fig.tight_layout()
    fig.savefig(OUT / "joint_trace_vx0.15.png", dpi=200)
    plt.close(fig)
    print("->", OUT / "joint_trace_vx0.15.png")


def stress(rows_nominal):
    """Bảng + đồ thị: danh nghĩa vs có nhiễu (đẩy + nhiễu IMU + trễ, evaluate.py --stress)."""
    f = OUT / "stress_episodes.csv"
    if not f.exists():
        return
    st = list(csv.DictReader(open(f, encoding="utf-8")))
    for r in st:
        for k in [m for m in NUM if m != "success"] + ["vx_cmd"]:
            r[k] = float(r[k])
        r["fell"] = r["fell"] == "True"
        r["success"] = float((not r["fell"]) and abs(r["v_fwd"] - r["vx_cmd"]) <= SUCC_V and abs(r["lateral"]) <= SUCC_LAT)
    s = summarize(st, lambda r: r["vx_cmd"])
    for r in s:
        r["vx_cmd"] = r.pop("key")
    write(OUT / "stress_summary.csv", s)
    nom = {(r["group"], r["key"]): r for r in summarize([r for r in rows_nominal if r["part"] == "main"], lambda r: r["vx_cmd"])}
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    groups = [g for g in COL if any(r["group"] == g for r in s)]
    speeds = sorted({r["vx_cmd"] for r in s})
    w = 0.8 / len(groups)
    for i, g in enumerate(groups):
        x = np.arange(len(speeds)) + (i - (len(groups) - 1) / 2) * w
        for a, met, sc in ((ax[0], "tau_sat", 1), (ax[1], "success", 100)):
            y = [sc * next(r[met] for r in s if r["group"] == g and r["vx_cmd"] == v) for v in speeds]
            e = [sc * next(r[met + "_sd"] for r in s if r["group"] == g and r["vx_cmd"] == v) for v in speeds]
            yn = [sc * nom[(g, v)][met] for v in speeds]
            a.bar(x, y, w * 0.92, color=COL[g], label=LBL[g], yerr=e if g != "gait" else None, capsize=2,
                  error_kw=dict(lw=0.8, ecolor=INK2))
            a.plot(x, yn, "_", color=INK, ms=14, mew=2, label="môi trường danh nghĩa" if i == 0 else None)
    for a in ax:
        a.set_xticks(range(len(speeds)), [f"{v:.2f}" for v in speeds])
        a.set_xlabel("Lệnh vận tốc (m/s)")
        a.grid(axis="y", lw=0.5)
    ax[0].set(ylabel="% thời gian servo bão hoà", title="Bão hoà servo khi có đẩy + nhiễu IMU + trễ")
    ax[1].set(ylabel="Lượt thành công (%)", title="Tỉ lệ thành công khi có nhiễu", ylim=(0, 105))
    ax[0].legend(fontsize=7, frameon=False)
    fig.text(0.01, 0.01, "Cột = có nhiễu (20 lượt × mỗi seed; thanh lỗi = SD giữa 3 seed); vạch đen = cùng bộ điều khiển "
             "trong môi trường danh nghĩa (10 lượt).", fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "stress_sat.png", dpi=200)
    plt.close(fig)
    print("->", OUT / "stress_sat.png")


def per_controller(rows):
    """Bảng từng bộ điều khiển (từng seed) + điểm chọn policy.
    Tiêu chí chọn (đặt trước khi xem kết quả, 11/12/2026): điểm = TB(tỉ lệ thành công ở 3 vận tốc danh nghĩa)
    + TB(tỉ lệ thành công trên toàn bộ lưới độ vững 1D + 2 heatmap); hoà thì chọn tau_rms (danh nghĩa) nhỏ hơn."""
    out = []
    for c in sorted({r["controller"] for r in rows}):
        rc = [r for r in rows if r["controller"] == c]
        main_ = [r for r in rc if r["part"] == "main"]
        rob = [r for r in rc if r["part"] != "main"]
        row = {"controller": c, "group": rc[0]["group"],
               "main_success": float(np.mean([r["success"] for r in main_])),
               "robust_success": float(np.mean([r["success"] for r in rob])),
               "main_falls": int(sum(r["fell"] for r in main_)), "robust_falls": int(sum(r["fell"] for r in rob)),
               "main_v_fwd_vx0.15": float(np.mean([r["v_fwd"] for r in main_ if r["vx_cmd"] == 0.15])),
               "main_abs_lateral": float(np.mean([abs(r["lateral"]) for r in main_])),
               "main_tau_sat": float(np.mean([r["tau_sat"] for r in main_])),
               "main_tau_rms": float(np.mean([r["tau_rms"] for r in main_]))}
        row["score"] = row["main_success"] + row["robust_success"]
        out.append(row)
    out.sort(key=lambda r: (-r["score"], r["main_tau_rms"]))
    write(OUT / "controller_summary.csv", out)
    return out


def select_policy(table):
    import json
    import shutil
    rl = [r for r in table if r["group"] != "gait"]
    if not rl:
        return None
    best = rl[0]
    name = f"{PREFIX}_{best['controller']}{SUFFIX}"
    src = ROOT / "runs" / name
    dst = ROOT / "policies" / name
    dst.mkdir(parents=True, exist_ok=True)
    for f in ("final_model.zip", "env_config.json"):
        shutil.copy2(src / f, dst / f)
    (dst / "selection.json").write_text(json.dumps({
        "chon": name,
        "tieu_chi": "điểm = TB tỉ lệ thành công ở vx 0.05/0.10/0.15 (10 lượt) + TB tỉ lệ thành công trên lưới độ vững "
                    "(1D khối lượng/ma sát/tải + 2 heatmap, vx 0.15); hoà -> tau_rms nhỏ hơn. Thành công = không ngã, "
                    "|v_fwd - v_lệnh| <= 0.03 m/s, |lệch ngang| <= 0.25 m sau 10 s.",
        "xep_hang": table}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("policy chọn ->", dst)
    return name


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    reward_curves()
    if (OUT / "suite_episodes.csv").exists():
        rows = load_rows()
        main_table(rows)
        robust_1d(rows)
        heatmap(rows, "heat_fric_load", "friction", "payload", "Hệ số ma sát", "Tải (kg)", "heatmap_fric_load")
        heatmap(rows, "heat_mass_load", "mass", "payload", "Hệ số khối lượng", "Tải (kg)", "heatmap_mass_load")
        stress(rows)
        summary_figure(rows)
        table = per_controller(rows)
        if "--select" in sys.argv:
            select_policy(table)
    joint_traces()


if __name__ == "__main__":
    sys.exit(main())
