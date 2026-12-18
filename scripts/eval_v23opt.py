"""B4 của LỆNH CHUẨN TTCS (17/12/2026): đánh giá đi thẳng 3M vs 6M (+ B2 hàm thưởng Leika) trên CÙNG một bộ.

Bộ điều khiển: dáng đi gốc; dr_s{0,1,2}_3M = runs/ttcs_residual_dr_sK_v23; dr_s{0,1,2}_6M = runs/ttcs_residual_dr_sK_v23opt
(huấn luyện tiếp, nếu bị dừng ở mốc cứng thì lấy checkpoint mới nhất); leikarew_dr_sK = runs/ttcs_leikarew_dr_sK_v23opt (B2).
Phần:
  main     : vx 0.05 / 0.10 / 0.15, môi trường danh nghĩa, 10 lượt
  robust   : vx 0.15, khối lượng ×0.8 / ×1.2, ma sát 0.5 / 1.2, tải 0.3 / 0.5 kg, đẩy ngẫu nhiên (như DR), 10 lượt mỗi ô
Seed đánh giá 5000+k (k = 0..9) — khác mọi seed môi trường lúc huấn luyện (sK·100 + 0..11, +1000 khi huấn luyện tiếp).
Tiêu chí đạt chuẩn KHÔNG đổi (11/12): không ngã, |v_fwd − lệnh| ≤ 0.03 m/s, |lệch ngang| ≤ 0.25 m sau 10 s.
Điểm chọn policy theo D-043: TB đạt chuẩn ở 3 vận tốc + TB đạt chuẩn trên các ô độ vững.

  python scripts/eval_v23opt.py                     # -> results/v2_3opt/eval/{episodes,summary}.csv, selection.json
  python scripts/eval_v23opt.py --select            # + chép policy chọn được vào policies/ttcs_fwd_dr_v23opt/
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.environ.setdefault("TNQ_SCENE", "scene_linkage.xml")
from robotdog.env import EnvConfig  # noqa: E402
import evaluate as EV  # noqa: E402
from plot_results import wilson  # noqa: E402

OUT = Path(os.environ.get("TNQ_OPT_EVAL_DIR", ROOT / "results" / "v2_3opt" / "eval"))
SEED0 = 5000
SPEEDS = [0.05, 0.10, 0.15]
ROBUST = [("mass_0.8", dict(mass=0.8)), ("mass_1.2", dict(mass=1.2)),
          ("fric_0.5", dict(friction=0.5)), ("fric_1.2", dict(friction=1.2)),
          ("load_0.3", dict(payload=0.3)), ("load_0.5", dict(payload=0.5)), ("push", dict(push=True))]
SUCC_V, SUCC_LAT = 0.03, 0.25
GAP_6M = 0.05   # 6M chỉ thay 3M nếu điểm D-043 cao hơn ≥ 0.05 (quyết trước khi xem số, D-063)


def model_path(run: Path) -> Path | None:
    f = run / "final_model.zip"
    if f.exists():
        return f
    ck = sorted((run / "ckpt").glob("ppo_*_steps.zip"), key=lambda p: int(p.stem.split("_")[1])) if (run / "ckpt").exists() else []
    return ck[-1] if ck else None


def controllers():
    c = [("gait", "gait", None)]
    for s in (0, 1, 2):
        for tag, run in (("3M", f"ttcs_residual_dr_s{s}_v23"), ("6M", f"ttcs_residual_dr_s{s}_v23opt")):
            p = model_path(ROOT / "runs" / run)
            if p is not None:
                c.append((f"dr_s{s}_{tag}", f"dr_{tag}", str(p)))
    for s in (0, 1, 2):
        p = model_path(ROOT / "runs" / f"ttcs_leikarew_dr_s{s}_v23opt")
        if p is not None:
            c.append((f"leikarew_dr_s{s}", "leikarew", str(p)))
    return c


def job(args):
    name, run, vx, seed, part, cfg = args
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    import torch
    torch.set_num_threads(1)
    m, f, ld = cfg.get("mass"), cfg.get("friction"), cfg.get("payload")
    ec = EnvConfig(resample_s=0, mass_range=None if m is None else (m, m),
                   friction_range=None if f is None else (f, f), payload_range=None if ld is None else (ld, ld),
                   push=bool(cfg.get("push", False)))
    res = EV.rollout(EV.load_policy(run), vx, 10.0, seed=seed, ecfg=ec)
    res["success"] = int((not res["fell"]) and abs(res["v_fwd"] - vx) <= SUCC_V and abs(res["lateral"]) <= SUCC_LAT)
    return dict(part=part, controller=name, **res)


def summarize(rows, ctrls):
    out = []
    for name, grp, run in ctrls:
        for part in ["main_0.05", "main_0.10", "main_0.15"] + [r for r, _ in ROBUST]:
            sel = [r for r in rows if r["controller"] == name and r["part"] == part]
            if not sel:
                continue
            k, n = sum(r["success"] for r in sel), len(sel)
            lo, hi = wilson(k, n)
            out.append(dict(controller=name, group=grp, part=part, n=n, succ_k=k, success=k / n, ci_lo=lo, ci_hi=hi,
                            fell=sum(int(r["fell"]) for r in sel), v_fwd=float(np.mean([r["v_fwd"] for r in sel])),
                            lateral_abs=float(np.mean([abs(r["lateral"]) for r in sel])),
                            tau_sat=float(np.mean([r["tau_sat"] for r in sel])), model=run or ""))
    return out


def score(summ, name):
    m = [s["success"] for s in summ if s["controller"] == name and s["part"].startswith("main")]
    r = [s["success"] for s in summ if s["controller"] == name and not s["part"].startswith("main")]
    return float(np.mean(m)), float(np.mean(r)), float(np.mean(m) + np.mean(r))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodes", type=int, default=10)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--select", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    ctrls = controllers()
    jobs = []
    for name, grp, run in ctrls:
        for vx in SPEEDS:
            jobs += [(name, run, vx, SEED0 + k, f"main_{vx:.2f}", {}) for k in range(a.episodes)]
        for part, cfg in ROBUST:
            jobs += [(name, run, 0.15, SEED0 + k, part, cfg) for k in range(a.episodes)]
    print(f"B4: {len(ctrls)} bộ điều khiển {[c[0] for c in ctrls]}, {len(jobs)} lượt", flush=True)
    from multiprocessing import get_context
    with get_context("forkserver").Pool(a.workers) as pool:
        rows = list(pool.imap_unordered(job, jobs, chunksize=2))
    rows.sort(key=lambda r: (r["controller"], r["part"], r["seed"]))
    EV.write_csv(OUT / "episodes.csv", rows)
    summ = summarize(rows, ctrls)
    EV.write_csv(OUT / "summary.csv", summ)
    sc = {n: dict(zip(("main", "robust", "score"), score(summ, n))) for n, _, _ in ctrls}
    for n in sc:
        sc[n]["model"] = next(r for nn, _, r in ctrls if nn == n) or ""
        sc[n]["tau_sat_main_0.15"] = next((s["tau_sat"] for s in summ if s["controller"] == n and s["part"] == "main_0.15"), None)
        print(f"  {n:16s} main {sc[n]['main']:.3f} robust {sc[n]['robust']:.3f} điểm {sc[n]['score']:.3f}")
    c3 = {n: v for n, v in sc.items() if n.endswith("_3M")}
    c6 = {n: v for n, v in sc.items() if n.endswith("_6M")}
    b3 = max(c3, key=lambda n: (c3[n]["score"], -c3[n]["tau_sat_main_0.15"])) if c3 else None
    b6 = max(c6, key=lambda n: (c6[n]["score"], -c6[n]["tau_sat_main_0.15"])) if c6 else None
    pick = b3
    if b6 and (b3 is None or c6[b6]["score"] - c3[b3]["score"] >= GAP_6M):
        pick = b6
    sel = dict(rule=f"D-043 (TB đạt chuẩn 3 vận tốc + TB đạt chuẩn độ vững); 6M thay 3M chỉ khi điểm cao hơn ≥ {GAP_6M}",
               best_3M=b3, best_6M=b6, picked=pick, scores=sc, eval_seeds=f"{SEED0}..{SEED0 + a.episodes - 1}")
    (OUT / "selection.json").write_text(json.dumps(sel, indent=2, ensure_ascii=False), encoding="utf-8")
    print("chọn:", pick, "(3M tốt nhất", b3, ", 6M tốt nhất", b6, ")")
    if a.select and pick:
        dst = ROOT / "policies" / "ttcs_fwd_dr_v23opt"
        if dst.exists():
            print("policies/ttcs_fwd_dr_v23opt đã có — không ghi đè"); return
        dst.mkdir(parents=True)
        shutil.copy2(sc[pick]["model"], dst / "final_model.zip")
        cfgsrc = Path(sc[pick]["model"]).parent
        cfgsrc = cfgsrc.parent if cfgsrc.name == "ckpt" else cfgsrc
        if (cfgsrc / "env_config.json").exists():
            shutil.copy2(cfgsrc / "env_config.json", dst / "env_config.json")
        (dst / "selection.json").write_text(json.dumps(dict(sel, source=sc[pick]["model"]), indent=2, ensure_ascii=False),
                                            encoding="utf-8")
        print("->", dst)


if __name__ == "__main__":
    main()
