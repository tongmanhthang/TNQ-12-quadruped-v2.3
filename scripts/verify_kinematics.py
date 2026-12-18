"""Kiểm tra động học thuận/nghịch (FK/IK) của chân TNQ-12 - mục 3.3 của yêu cầu.

Bốn phép kiểm (mỗi phép trả lời một câu hỏi khác nhau):
  K1. FK -> IK -> FK (vòng kín, Python)      : IK có giải đúng công thức FK không?
  K2. FK Python so với MuJoCo (mô hình MJCF) : công thức có khớp mô hình mô phỏng dùng để huấn luyện không?
  K3. FK Python so với Fusion (CAD thật)      : công thức có khớp cấu trúc cơ khí đã vẽ không?
                                               (đọc cad/v2_2/fusion_fk_measurements.json: Fusion đặt góc khớp, đo tâm bàn chân)
  K4. Điểm ngoài vùng làm việc / vượt giới hạn khớp: IK có báo lỗi đúng và trả về góc an toàn không?

Kết quả: results/kinematics/kinematics_report.json + *.csv + hình workspace_*.png
Chạy:  python scripts/verify_kinematics.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from robotdog.config import CFG, joint_limits  # noqa: E402
from robotdog.kinematics import leg_fk, leg_ik, leg_ik_info, stand_pose  # noqa: E402

OUT = ROOT / "results" / "kinematics"
LEGS = CFG.leg_names
N = 20000


def lims(leg):
    return np.array([joint_limits(k, leg) for k in ("abad", "hip", "knee")])


def k1_roundtrip(rng):
    """Lấy mẫu góc khớp đều trong giới hạn -> FK -> IK -> FK.
    IK chọn nhánh 'bàn chân dưới khớp hip trong mặt phẳng chân' (z' < 0) và 'gối gập về sau' (knee < 0).
    Các tổ hợp góc làm bàn chân lên TRÊN mặt phẳng ngang qua hip (z' >= 0, chỉ có ở chân trước khi hip rất âm
    và gối gập mạnh) là nghiệm của nhánh kia: cùng một điểm có 2 bộ góc, IK trả bộ còn lại -> tách riêng, không tính là lỗi."""
    rows, res = [], {}
    l1, l2 = CFG.femur, CFG.tibia
    for leg in LEGS:
        L = lims(leg)
        q = rng.uniform(L[:, 0], L[:, 1], size=(N, 3))
        side = CFG.side(leg)
        ep, eq, nok, nbranch = [], [], 0, 0
        for qi in q:
            zp = -l1 * np.cos(qi[1]) - l2 * np.cos(qi[1] + qi[2])
            if zp >= -1e-6:
                nbranch += 1
                continue
            p = leg_fk(qi, side)
            q2, ok = leg_ik(p, side, CFG, leg)
            nok += not ok
            ep.append(np.linalg.norm(leg_fk(q2, side) - p))
            eq.append(np.abs(q2 - qi).max())
        ep, eq = np.array(ep), np.array(eq)
        res[leg] = dict(samples=N, other_branch_foot_above_hip=int(nbranch), tested=int(len(ep)), ik_reported_fail=int(nok),
                        pos_err_max_mm=float(ep.max() * 1e3), pos_err_mean_mm=float(ep.mean() * 1e3), q_err_max_rad=float(eq.max()))
        rows.append([leg, N, nbranch, len(ep), nok, f"{ep.max()*1e3:.3e}", f"{ep.mean()*1e3:.3e}", f"{eq.max():.3e}"])
    with open(OUT / "K1_roundtrip.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["leg", "samples", "other_branch", "tested", "ik_fail", "pos_err_max_mm", "pos_err_mean_mm", "q_err_max_rad"])
        w.writerows(rows)
    return res


def k2_mujoco(rng):
    import mujoco
    m = mujoco.MjModel.from_xml_path(str(ROOT / "models" / "scene.xml"))
    d = mujoco.MjData(m)
    adr = {m.joint(i).name: m.jnt_qposadr[i] for i in range(m.njnt)}
    res = {}
    for leg in LEGS:
        L = lims(leg)
        side = CFG.side(leg)
        site = m.site(f"{leg}_foot_site").id
        e = []
        for qi in rng.uniform(L[:, 0], L[:, 1], size=(2000, 3)):
            d.qpos[:] = 0; d.qpos[3] = 1.0
            for k, v in zip(("abad", "hip", "knee"), qi):
                d.qpos[adr[f"{leg}_{k}"]] = v
            mujoco.mj_kinematics(m, d)
            p_mj = d.site_xpos[site] - d.xpos[m.body("base").id]
            p_py = CFG.hip_pos(leg) + leg_fk(qi, side)
            e.append(np.linalg.norm(p_mj - p_py))
        res[leg] = dict(samples=2000, err_max_mm=float(np.max(e) * 1e3))
    return res


def k3_fusion():
    path = ROOT / "cad" / "v2_2" / "fusion_fk_measurements.json"
    data = json.loads(path.read_text())
    base_world = np.array([0.0, 0.0, 217.0])  # [CAD] gốc thân trong Fusion: (0, 0, 217) mm
    rows, res = [], {}
    for leg, poses in data.items():
        side = CFG.side(leg)
        errs = []
        for r in poses:
            q = np.array(r["q_urdf"])
            p_cad = (np.array(r["world_mm"]["foot"]) - base_world) / 1000.0
            p_py = CFG.hip_pos(leg) + leg_fk(q, side)
            e = np.linalg.norm(p_cad - p_py)
            errs.append(e)
            q_ik, ok = leg_ik(p_cad - CFG.hip_pos(leg), side, CFG, leg)
            rows.append([leg, *np.round(q, 4), *np.round(p_cad * 1e3, 3), *np.round(p_py * 1e3, 3), f"{e*1e3:.3f}",
                         *np.round(q_ik, 4), f"{np.abs(q_ik-q).max():.2e}", ok])
        res[leg] = dict(poses=len(poses), err_max_mm=float(max(errs) * 1e3), err_mean_mm=float(np.mean(errs) * 1e3))
    with open(OUT / "K3_fusion_vs_python.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["leg", "q_abad", "q_hip", "q_knee", "cad_x_mm", "cad_y_mm", "cad_z_mm", "py_x_mm", "py_y_mm", "py_z_mm",
                    "err_mm", "ik_abad", "ik_hip", "ik_knee", "ik_q_err_rad", "ik_ok"])
        w.writerows(rows)
    return res


def k4_out_of_workspace():
    leg, side = "FL", 1.0
    l1, l2, d = CFG.femur, CFG.tibia, CFG.abad_offset
    cases = {
        "dung_binh_thuong (0,72,-205) mm": [0.0, d, -0.205],
        "qua_xa (0,72,-300) mm, > l1+l2": [0.0, d, -0.300],
        "trong_tru_abad (0,30,0) mm, |yz|<d": [0.0, 0.030, 0.0],
        "qua_gan (0,72,-5) mm": [0.0, d, -0.005],
        "vuot_hip (-0.24,72,-0.05) m": [-0.24, d, -0.05],
        "vuot_abad_vao (0,0,-0.205)": [0.0, 0.0, -0.205],
        "vuot_knee (0,72,-0.248) gan duoi thang": [0.0, d, -0.248],
    }
    out = {}
    for k, p in cases.items():
        info = leg_ik_info(np.array(p), side, CFG, leg)
        L = lims(leg)
        out[k] = dict(target_mm=[round(v * 1e3, 1) for v in p], q=np.round(info["q"], 4).tolist(),
                      q_raw=np.round(info["q_raw"], 4).tolist(), reachable=info["reachable"],
                      within_limits=info["within_limits"], reason=info["reason"],
                      reached_mm=np.round(info["p_reached"] * 1e3, 1).tolist(), error_mm=round(info["error"] * 1e3, 2),
                      q_inside_limits=bool(np.all(info["q"] >= L[:, 0] - 1e-9) and np.all(info["q"] <= L[:, 1] + 1e-9)))
    return out


def workspace_plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 5))
    for a, leg in zip(ax, ("FL", "RL")):
        L = lims(leg)
        rng = np.random.default_rng(1)
        q = rng.uniform(L[:, 0], L[:, 1], size=(15000, 3))
        q[:, 0] = 0.0
        P = np.array([leg_fk(qi, 1.0) for qi in q]) * 1e3
        a.scatter(P[:, 0], P[:, 2], s=1, alpha=0.3, label="bàn chân (abad = 0)")
        stand = leg_fk(stand_pose()[0:3], 1.0) * 1e3
        a.plot(0, 0, "k+", ms=12, label="khớp hip (gốc)")
        a.plot(stand[0], stand[2], "r*", ms=12, label="tư thế đứng")
        a.set_title(f"Vùng làm việc mặt phẳng sagittal - chân {leg}\nhip {L[1,0]:.2f}..{L[1,1]:.2f}, knee {L[2,0]:.2f}..{L[2,1]:.2f} rad")
        a.set_xlabel("x (mm, + về trước)"); a.set_ylabel("z (mm, + lên)"); a.axis("equal"); a.grid(alpha=0.3); a.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "workspace_sagittal.png", dpi=150)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    rep = {"K1_roundtrip": k1_roundtrip(rng), "K2_python_vs_mujoco": k2_mujoco(rng),
           "K3_python_vs_fusion": k3_fusion(), "K4_out_of_workspace": k4_out_of_workspace()}
    workspace_plot()
    (OUT / "kinematics_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
