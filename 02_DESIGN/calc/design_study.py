"""Nghiên cứu chọn kích thước chân dựa trên servo thật (DS3225-class 25 kg.cm) - chạy TRƯỚC khi chốt CAD.

  python 02_DESIGN/calc/design_study.py            # tính tĩnh + mô phỏng dáng đi cho mọi phương án
Kết quả: 02_DESIGN/calc/design_study_results.csv (+ in ra màn hình).

Mỗi phương án được chạy trong 1 tiến trình riêng: thay robotdog.config.CFG trước khi import các module khác,
sinh MJCF tạm, chạy dáng đi trot gốc (không RL) 10 s ở 0.1 và 0.2 m/s, 3 pha khởi đầu và đo mô-men khớp.
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

G = 9.81
STALL_68V = 25 * 0.0980665      # N.m  [nhà bán / DS3225: 25 kg.cm @ 6.8 V]
STALL_6V = 23 * 0.0980665       # N.m  [nội suy tuyến tính 21 @5 V -> 25 @6.8 V, ước tính]

VARIANTS = {
    # tên: (coxa/abad_offset, femur, tibia, L, W, tổng khối lượng kg, chiều cao đứng)
    "A_SpotMicro_Leika_std": (0.0605, 0.1112, 0.1185, 0.2075, 0.078, 2.40, 0.185),
    "B_ThangDog_v0":         (0.060, 0.120, 0.130, 0.230, 0.100, 2.75, 0.205),
    "C_ThangDog_v1_de_xuat": (0.062, 0.115, 0.125, 0.220, 0.090, 2.45, 0.195),
    "D_v1_nang_hon":         (0.062, 0.115, 0.125, 0.220, 0.090, 2.80, 0.195),
    "E_ThangDog_v1_CHOT":    (0.060, 0.120, 0.130, 0.230, 0.086, 2.45, 0.205),
    "F_CAD_v1_cuoi":         (0.072, 0.120, 0.130, 0.230, 0.086, 2.23, 0.205),
}


def static(c, l1, l2, L, W, m, h):
    import numpy as np
    D = (h * h - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    q3 = -np.arccos(D)
    q2 = -np.arctan2(l2 * np.sin(q3), l1 + l2 * np.cos(q3))
    arm_knee = l1 * np.sin(q2)
    F4, F2 = m * G / 4, m * G / 2
    reach = l1 + l2
    out = dict(
        stand_hip_deg=float(np.degrees(q2)), stand_knee_deg=float(np.degrees(q3)),
        knee_arm_mm=arm_knee * 1000,
        knee_static_4leg_Nm=F4 * arm_knee, knee_static_2leg_Nm=F2 * arm_knee,
        abad_static_2leg_Nm=F2 * c,
        knee_2leg_pct_stall=100 * F2 * arm_knee / STALL_68V,
        reach_mm=reach * 1000, body_h_range_mm=f"{0.45*reach*1000:.0f}-{0.9*reach*1000:.0f}",
        max_step_mm=0.8 * reach * 1000 * 0.5,   # Leika: max_step = 0.8*reach (cả bước); ở đây nửa bước an toàn
        footprint_mm=f"{L*1000:.0f}x{(W+2*c)*1000:.0f}",
    )
    return {k: (round(float(v), 3) if not isinstance(v, str) else v) for k, v in out.items()}


CHILD = r'''
import json, sys, dataclasses, numpy as np, tempfile, shutil
from pathlib import Path
ROOT = Path(sys.argv[1]); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
c, l1, l2, L, W, m, h = json.loads(sys.argv[2])
import robotdog.config as C
legs_m = 4 * (C.CFG.shoulder_mass + C.CFG.femur_mass + C.CFG.tibia_mass)
C.CFG = dataclasses.replace(C.CFG, abad_offset=c, femur=l1, tibia=l2, hip_x=L/2, hip_y=W/2,
                            body_mass=m - legs_m, stand_height=h)
import robotdog.kinematics, robotdog.gait, gen_model
tmp = Path(tempfile.mkdtemp())
gen_model.MODELS = tmp          # thư mục không có mesh -> dùng khối cơ bản
(tmp / "tnq12.xml").write_text(gen_model.mjcf(C.CFG))
(tmp / "scene.xml").write_text(gen_model.SCENE)
import robotdog.env as E
E.SCENE = tmp / "scene.xml"
T = []; falls = 0; dists = []
for vx in (0.1, 0.2):
    for seed in (0, 1, 2):
        env = E.TNQ12Env(E.EnvConfig(resample_s=0)); env.fixed_cmd = [vx, 0, 0]; env.reset(seed=seed)
        Ti = []
        for t in range(500):
            o, r, d, tr, info = env.step(np.zeros(12)); Ti.append(np.abs(env.data.actuator_force).reshape(4, 3).copy())
            if d: falls += 1; break
        T += Ti[50:]; dists.append(env.data.qpos[0] / (len(Ti) * 0.02) / vx)
T = np.array(T); lim = C.CFG.servo.torque_limit
out = dict(falls_of_6=falls, speed_ratio=float(np.mean(dists)),
           knee_mean=float(T[:, :, 2].mean()), knee_p95=float(np.percentile(T[:, :, 2], 95)),
           hip_mean=float(T[:, :, 1].mean()), hip_p95=float(np.percentile(T[:, :, 1], 95)),
           abad_mean=float(T[:, :, 0].mean()), abad_p95=float(np.percentile(T[:, :, 0], 95)),
           sat_pct=float(100 * (T >= 0.98 * lim).mean()))
shutil.rmtree(tmp); print("JSON" + json.dumps(out))
'''


def main():
    rows = []
    for name, v in VARIANTS.items():
        s = static(*v)
        r = subprocess.run([sys.executable, "-c", CHILD, str(ROOT), json.dumps(v)], capture_output=True, text=True)
        line = [x for x in r.stdout.splitlines() if x.startswith("JSON")]
        sim = json.loads(line[0][4:]) if line else {"error": r.stderr[-300:]}
        row = dict(variant=name, coxa=v[0], femur=v[1], tibia=v[2], L=v[3], W=v[4], mass_kg=v[5], stand_h=v[6], **s, **sim)
        rows.append(row)
        print(name, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in row.items() if k != "variant"})
    with open(OUT / "design_study_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
