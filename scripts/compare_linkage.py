"""So sánh bản gối VÒNG KÍN (models/scene_linkage.xml) với bản TƯƠNG ĐƯƠNG (models/scene.xml) — D-060, 16/12/2026.

Bản tương đương: servo gối đặt thẳng tại khớp gối (tỉ lệ 1:1), khối lượng tay quay + thanh đẩy gộp vào đùi.
Bản vòng kín:    servo gối trên đùi (z -58 mm) -> tay quay r 22 -> thanh đẩy 62 mm -> chốt cẳng; equality connect khép vòng.

Chạy dáng đi gốc (không RL) 10 s cho các lệnh của LỆNH 1 mục 1b, mỗi lệnh N seed, cùng seed cho hai bản. Đo:
  góc gối (trung bình, biên độ), mô-men servo gối RMS/đỉnh, sat_frac, ngã, nghiêng thân lớn nhất,
  lực thanh đẩy (chỉ bản vòng kín: lực ràng buộc equality, so với 189 / 251 N của check_knee_linkage).
Tiêu chí (LỆNH 0/1): |ΔRMS mô-men gối| ≤ 3 % VÀ số lượt ngã không đổi -> huấn luyện bằng bản tương đương.

  python scripts/compare_linkage.py --seeds 5 --out results/v2_3/linkage_compare
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

CMDS = [("tien_0.15", 0.15, 0.0, 0.0), ("lui_-0.15", -0.15, 0.0, 0.0),
        ("trai_0.05", 0.0, 0.05, 0.0), ("phai_-0.05", 0.0, -0.05, 0.0),
        ("quay_trai_0.5", 0.0, 0.0, 0.5), ("quay_phai_-0.5", 0.0, 0.0, -0.5)]
SCENES = {"tuong_duong": "scene.xml", "vong_kin": "scene_linkage.xml"}


def run(job):
    model_name, cmd, vx, vy, wz, seed, seconds = job
    import mujoco
    from robotdog.env import EnvConfig, TNQ12Env
    env = TNQ12Env(EnvConfig(resample_s=0, scene=SCENES[model_name]))
    env.fixed_cmd = [vx, vy, wz]
    env.reset(seed=seed)
    m, d = env.model, env.data
    knee_act = [m.actuator(f"{l}_knee_act").id for l in ("FL", "FR", "RL", "RR")]
    knee_q = env.leg_qadr[2::3]
    eq_ids = list(range(m.neq))
    tau, q, sat, rod, tilt = [], [], [], [], []
    fell = False
    n = int(seconds / 0.02)
    for _ in range(n):
        _, _, done, _, info = env.step(np.zeros(12))
        tau.append(d.actuator_force[knee_act].copy())
        q.append(d.qpos[knee_q].copy())
        sat.append(info["sat_frac"])
        gz = env.base_state()[3][2]
        tilt.append(float(np.degrees(np.arccos(np.clip(-gz, -1, 1)))))
        if eq_ids:
            f = np.zeros(4)
            for i in range(d.nefc):
                if d.efc_type[i] == mujoco.mjtConstraint.mjCNSTR_EQUALITY:
                    f[d.efc_id[i]] += d.efc_force[i] ** 2
            rod.append(np.sqrt(f))
        if done:
            fell = True
            break
    tau, q = np.array(tau), np.array(q)
    out = dict(model=model_name, cmd=cmd, vx=vx, vy=vy, wz=wz, seed=seed, fell=int(fell), steps=len(tau),
               knee_tau_rms=float(np.sqrt(np.mean(tau ** 2))), knee_tau_peak=float(np.max(np.abs(tau))),
               knee_q_mean=float(np.mean(q)), knee_q_range=float(np.mean(q.max(0) - q.min(0))),
               sat_frac=float(np.mean(sat)), tilt_max=float(np.max(tilt)))
    if rod:
        rod = np.array(rod)
        out.update(rod_force_p99=float(np.percentile(rod, 99)), rod_force_max=float(rod.max()),
                   rod_force_mean=float(rod.mean()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--seconds", type=float, default=10.0)
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--out", default=str(ROOT / "results" / "v2_3" / "linkage_compare"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(mn, c, vx, vy, wz, s, a.seconds) for c, vx, vy, wz in CMDS for mn in SCENES for s in range(a.seeds)]
    with ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(run, jobs))
    import csv
    keys = list(rows[0].keys()) + [k for k in ("rod_force_p99", "rod_force_max", "rod_force_mean") if k not in rows[0]]
    with open(out / "episodes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    summ = []
    for c, *_ in CMDS:
        r = {mn: [x for x in rows if x["cmd"] == c and x["model"] == mn] for mn in SCENES}
        agg = {}
        for mn, xs in r.items():
            agg[mn] = {k: float(np.mean([x[k] for x in xs])) for k in
                       ("knee_tau_rms", "knee_tau_peak", "knee_q_mean", "knee_q_range", "sat_frac", "tilt_max")}
            agg[mn]["falls"] = int(sum(x["fell"] for x in xs))
            if mn == "vong_kin":
                agg[mn]["rod_force_p99"] = float(np.mean([x["rod_force_p99"] for x in xs]))
                agg[mn]["rod_force_max"] = float(np.max([x["rod_force_max"] for x in xs]))
        e, v = agg["tuong_duong"], agg["vong_kin"]
        summ.append(dict(cmd=c, n=a.seeds,
                         rms_eq=e["knee_tau_rms"], rms_loop=v["knee_tau_rms"],
                         d_rms_pct=100 * (v["knee_tau_rms"] - e["knee_tau_rms"]) / e["knee_tau_rms"],
                         peak_eq=e["knee_tau_peak"], peak_loop=v["knee_tau_peak"],
                         sat_eq=e["sat_frac"], sat_loop=v["sat_frac"],
                         q_mean_eq=e["knee_q_mean"], q_mean_loop=v["knee_q_mean"],
                         q_range_eq=e["knee_q_range"], q_range_loop=v["knee_q_range"],
                         tilt_eq=e["tilt_max"], tilt_loop=v["tilt_max"],
                         falls_eq=e["falls"], falls_loop=v["falls"],
                         rod_p99=v["rod_force_p99"], rod_max=v["rod_force_max"]))
    with open(out / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(summ[0].keys()))
        w.writeheader()
        w.writerows(summ)
    max_d = max(abs(s["d_rms_pct"]) for s in summ)
    falls_same = all(s["falls_eq"] == s["falls_loop"] for s in summ)
    verdict = "tuong_duong" if (max_d <= 3.0 and falls_same) else "vong_kin"
    res = dict(max_abs_d_rms_pct=max_d, falls_same=falls_same, chon=verdict, seeds=a.seeds, seconds=a.seconds,
               tieu_chi="|ΔRMS mô-men gối| ≤ 3 % và số lượt ngã không đổi -> tương đương; ngược lại -> vòng kín")
    (out / "verdict.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{'lệnh':16s} {'RMS tđ':>7s} {'RMS vk':>7s} {'Δ%':>6s} {'đỉnh tđ':>7s} {'đỉnh vk':>7s} {'sat tđ':>6s} {'sat vk':>6s} "
          f"{'ngã':>5s} {'F p99':>6s} {'F max':>6s}")
    for s in summ:
        print(f"{s['cmd']:16s} {s['rms_eq']:7.3f} {s['rms_loop']:7.3f} {s['d_rms_pct']:6.1f} {s['peak_eq']:7.3f} "
              f"{s['peak_loop']:7.3f} {s['sat_eq']:6.3f} {s['sat_loop']:6.3f} {s['falls_eq']}/{s['falls_loop']:<3d} "
              f"{s['rod_p99']:6.0f} {s['rod_max']:6.0f}")
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
