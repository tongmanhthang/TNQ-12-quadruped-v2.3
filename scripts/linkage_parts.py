"""Tách tay quay + thanh đẩy cơ cấu gối v2.3 thành khâu riêng cho mô hình vòng kín (D-060, 16/12/2026).

Đầu vào : cad/v2_3/linkage_check_stl/FL_thigh__*.stl (body chân FL xuất từ Fusion, hệ đùi, mm, tư thế CAD gối 1.23 rad)
          cad/v2_3/body_manifest.json (khối lượng từng body theo vật liệu Fusion)
Đầu ra  : models/linkage_v2_3.json  - khối lượng, trọng tâm, quán tính (hệ khâu, q = 0) của tay quay và thanh đẩy chân FL
                                        + phần cần TRỪ khỏi đùi (hệ đùi, tư thế CAD) ; chân phải lấy đối xứng y
          models/meshes_v2_3/{knee_crank,knee_rod}_FL.stl, *_FR.stl (mesh hiển thị đã đưa về hệ khâu; FR = đối xứng y)
Chạy    : python scripts/linkage_parts.py   (cần trimesh; gen_model.py chỉ đọc JSON nên vẫn chạy được trên Windows)

Quy ước (giống scripts/check_knee_linkage.py): hệ đùi, trục servo gối S = (0, 0, -58) mm, trục gối K = (0, 0, -120) mm,
tay quay r = 22 mm, góc tay quay theta (từ -z về +x) = beta + DELTA, beta = -q_knee; CAD vẽ ở beta0 = 1.23 rad.
Khâu tay quay (khớp {leg}_knee_servo, trục y qua S): q_servo = q_knee khi vòng kín (tỉ lệ 1:1).
Khâu thanh đẩy (khớp {leg}_knee_rod tại chốt A trên tay quay): song song đùi khi q_rod = -q_servo.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "cad" / "v2_3" / "linkage_check_stl"
ZS, ZK, R, DELTA, BETA0 = -58.0, -120.0, 22.0, 0.0958, 1.23
CRANK = ["horn_disc_25T_knee", "knee_crank_plate_Al_2.5", "screw_M3x6_horn_knee_x4", "pin_ISO7379_d4_M3_crank",
         "nut_M3_DIN439_thin_crank"]
ROD = ["knee_link_rod_Al_6x2.5"]


def Ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def mass_of(manifest, body):
    m = [b["mass_g"] for b in manifest if b["component"] == "FL_thigh" and b["body"] == body]
    assert len(m) == 1, body
    return m[0] / 1000.0


def group(names, manifest, to_local):
    """Gộp các body: trả về (mesh hệ khâu mm, khối lượng kg, com hệ khâu m, I quanh com hệ khâu kg·m², com hệ đùi CAD m,
    I quanh gốc đùi hệ đùi CAD kg·m²)."""
    meshes, M, S1_th, J_th, S1_lo, J_lo = [], 0.0, np.zeros(3), np.zeros((3, 3)), np.zeros(3), np.zeros((3, 3))
    for n in names:
        mth = trimesh.load(SRC / f"FL_thigh__{n}.stl")
        mass = mass_of(manifest, n)
        for mesh, S1, J in ((mth, "th", None), (to_local(mth), "lo", None)):
            mesh = mesh.copy()
            mesh.density = mass / mesh.volume                      # kg/mm³ -> khối lượng đúng, quán tính kg·mm²
            mp = mesh.mass_properties
            c = mp["center_mass"] * 1e-3
            I_c = mp["inertia"] * 1e-6                             # kg·mm² -> kg·m²
            I_o = I_c + mass * (np.dot(c, c) * np.eye(3) - np.outer(c, c))
            if S1 == "th":
                S1_th += mass * c
                J_th += I_o
            else:
                S1_lo += mass * c
                J_lo += I_o
                meshes.append(mesh)
        M += mass
    c_th, c_lo = S1_th / M, S1_lo / M
    I_lo_c = J_lo - M * (np.dot(c_lo, c_lo) * np.eye(3) - np.outer(c_lo, c_lo))
    return trimesh.util.concatenate(meshes), M, c_lo, I_lo_c, c_th, J_th


def main():
    manifest = json.loads((ROOT / "cad" / "v2_3" / "body_manifest.json").read_text(encoding="utf-8"))
    S = np.array([0.0, 0.0, ZS])
    th0 = BETA0 + DELTA
    A_cad = np.array([R * math.sin(th0), 0.0, ZS - R * math.cos(th0)])
    # tay quay: hệ khâu gốc tại S, trùng hệ đùi khi q_servo = 0; ở CAD q_servo = -BETA0 -> p_local = Ry(BETA0)(p - S)
    crank_local = lambda m: m.copy().apply_transform(np.vstack([np.hstack([Ry(BETA0), (-Ry(BETA0) @ S)[:, None]]), [0, 0, 0, 1]]))  # noqa: E731
    # thanh đẩy: hệ khâu gốc tại chốt A, cùng hướng đùi khi song song -> p_local = p - A_cad
    rod_local = lambda m: m.copy().apply_translation(-A_cad)  # noqa: E731
    mc, Mc, cc, Ic, cc_th, Jc_th = group(CRANK, manifest, crank_local)
    mr, Mr, cr, Ir, cr_th, Jr_th = group(ROD, manifest, rod_local)
    y_rod = float(mr.center_mass[1]) * 1e-3   # chốt/thanh đẩy nằm ở mặt phẳng y này (hệ đùi FL)
    out_dir = ROOT / "models" / "meshes_v2_3"
    for name, mesh in (("knee_crank", mc), ("knee_rod", mr)):
        mesh.export(out_dir / f"{name}_FL.stl")
        mir = mesh.copy()
        mir.apply_transform(np.diag([1, -1, 1, 1]))
        mir.invert()                                        # đối xứng làm ngược pháp tuyến -> lật lại
        mir.export(out_dir / f"{name}_FR.stl")
    A_loc = [R * math.sin(DELTA) * 1e-3, 0.0, -R * math.cos(DELTA) * 1e-3]
    res = {
        "_note": "Sinh bởi scripts/linkage_parts.py (D-060). Hệ khâu chân FL; chân phải: đổi dấu y, ixy, iyz. "
                 "subtract_from_thigh: khối lượng + mô-men bậc 1/2 quanh gốc đùi (tư thế CAD) cần trừ khỏi đùi.",
        "geometry_m": {"servo_axis": [0, 0, ZS * 1e-3], "knee_axis": [0, 0, ZK * 1e-3], "crank_r": R * 1e-3,
                       "rod_len": (ZS - ZK) * 1e-3, "delta": DELTA, "beta0_cad": BETA0, "crank_pin_local": A_loc,
                       "y_rod": y_rod},
        "crank": {"parts": CRANK, "mass": Mc, "com": cc.tolist(), "inertia_c": Ic.tolist()},
        "rod": {"parts": ROD, "mass": Mr, "com": cr.tolist(), "inertia_c": Ir.tolist()},
        "subtract_from_thigh": {"mass": Mc + Mr, "S1": (Mc * cc_th + Mr * cr_th).tolist(), "J_origin": (Jc_th + Jr_th).tolist()},
    }
    (ROOT / "models" / "linkage_v2_3.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(f"tay quay {Mc * 1e3:.2f} g, thanh đẩy {Mr * 1e3:.2f} g (chân FL), y thanh = {y_rod * 1e3:.2f} mm")
    print("->", ROOT / "models" / "linkage_v2_3.json", "+ meshes_v2_3/knee_{crank,rod}_{FL,FR}.stl")


if __name__ == "__main__":
    main()
