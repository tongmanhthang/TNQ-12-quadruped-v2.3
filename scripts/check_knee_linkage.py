"""Kiểm cơ cấu gối v2.3 (servo gối trên đùi + tay quay r = 22 mm + thanh đẩy hình bình hành) - hình học + lực.

Vì sao cần: CAD Fusion vẽ tay quay/thanh đẩy ở MỘT góc (gối đứng 1.23 rad). Khi gối quay, tay quay quay quanh trục servo
và thanh đẩy tịnh tiến (luôn song song đùi) -> phải kiểm va chạm/khe hở trên TOÀN hành trình gối, cộng với giá vai
(chạc ổ bi ngoài) trên toàn hành trình hông. Script này dựng lại chuyển động đó từ mesh từng body (STL, hệ component).

Quy ước (hệ đùi, mm): trục hông tại gốc, trục servo gối tại (0, ZS), trục gối tại (0, -120). beta = -q_knee (URDF) > 0.
Góc tay quay theta (đo từ hướng -z về +x) = beta + DELTA. Điểm chết khi theta = 0 hoặc pi.

Đầu vào : cad/v2_3/linkage_check_stl/*.stl (body chân FL xuất từ Fusion) + models/meshes_v2_3/FL_shoulder.stl
Đầu ra  : in bảng + results/knee_linkage_v2_3.json
Chạy    : python scripts/check_knee_linkage.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import fcl
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "cad" / "v2_3" / "linkage_check_stl"
ZS, R, DELTA, BETA0 = -58.0, 22.0, 0.0958, 1.23
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robotdog.config import KNEE  # noqa: E402
BETA_RANGE = (-KNEE[1], -KNEE[0])     # = -KNEE trong robotdog/config.py (v2.3: 0.35..2.25, D-052)
HIP_RANGE = (-1.60, 1.60)            # bao cả hông trước (-1.2..1.2) và sau (0..1.6), cả 2 chiều dấu
ABAD_OFFSET = 72.0
TAU = {"gioi_han_mo_phong_1.79": 1.79, "ket_servo_2.38": 24.3 * 0.0980665}


def load(name):
    m = trimesh.load(SRC / f"{name}.stl")
    return m


def bvh(m):
    b = fcl.BVHModel(); b.beginModel(len(m.vertices), len(m.faces))
    b.addSubModel(np.asarray(m.vertices, float), np.asarray(m.faces, np.int32)); b.endModel()
    return b


def Ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def obj(m, Rm=np.eye(3), t=np.zeros(3)):
    return fcl.CollisionObject(bvh(m), fcl.Transform(Rm, np.asarray(t, float)))


def dist(a, b):
    req = fcl.DistanceRequest(enable_nearest_points=False); res = fcl.DistanceResult()
    d = fcl.distance(a, b, req, res)
    if d <= 0:   # chồng lấn: lấy độ sâu xuyên
        cr = fcl.CollisionRequest(enable_contact=True, num_max_contacts=50); cres = fcl.CollisionResult()
        fcl.collide(a, b, cr, cres)
        return -max((c.penetration_depth for c in cres.contacts), default=0.0)
    return d


def main():
    T = {n: load("FL_thigh__" + n) for n in ["femur_v23_inner", "femur_v23_outer", "bearing_635ZZ_knee_outer"]}
    crank = {n: load("FL_thigh__" + n) for n in ["horn_disc_25T_knee", "knee_crank_plate_Al_2.5", "screw_M3x6_horn_knee_x4",
                                                 "pin_ISO7379_d4_M3_crank", "nut_M3_DIN439_thin_crank"]}
    rod = load("FL_thigh__knee_link_rod_Al_6x2.5")
    calf = {n: load("FL_calf__" + n) for n in ["calf_v23", "foot_paw_TPU_dog", "bolt_M3x18_ISO4762_foot_v23", "spacer_8x5.1x6.5_knee",
                                               "pin_ISO7379_d4x16_M3_calf_through", "nut_M3_DIN439_thin_calf"]}
    shoulder = trimesh.load(ROOT / "models" / "meshes_v2_3" / "FL_shoulder.stl")
    T_obj = {n: obj(m) for n, m in T.items()}
    out = {"beta": [], "min_mm": {}, "worst": {}}
    pairs_min = {}

    def upd(k, v, beta):
        if k not in pairs_min or v < pairs_min[k][0]:
            pairs_min[k] = (v, beta)

    for beta in np.linspace(*BETA_RANGE, 46):
        dth = beta - BETA0
        Rc = Ry(-dth); c0 = np.array([0, 0, ZS])
        tc = c0 - Rc @ c0                                   # quay quanh trục servo
        pin_d = R * np.array([math.sin(beta + DELTA) - math.sin(BETA0 + DELTA), 0, -(math.cos(beta + DELTA) - math.cos(BETA0 + DELTA))])
        Rk = Ry(-beta); tk = np.array([0, 0, -120.0])
        C_obj = {n: obj(m, Rc, tc) for n, m in crank.items()}
        rod_o = obj(rod, np.eye(3), pin_d)
        K_obj = {n: obj(m, Rk, tk) for n, m in calf.items()}
        for cn, co in C_obj.items():
            for tn, to in T_obj.items():
                upd(f"tay_quay[{cn}]-dui[{tn}]", dist(co, to), beta)
            for kn, ko in K_obj.items():
                upd(f"tay_quay[{cn}]-cang[{kn}]", dist(co, ko), beta)
        for tn, to in T_obj.items():
            upd(f"thanh_day-dui[{tn}]", dist(rod_o, to), beta)
        for kn, ko in K_obj.items():
            if kn != "pin_ISO7379_d4x16_M3_calf_through":       # chốt dưới xuyên lỗ thanh (có chủ ý)
                upd(f"thanh_day-cang[{kn}]", dist(rod_o, ko), beta)
        for cn in ["horn_disc_25T_knee", "knee_crank_plate_Al_2.5", "screw_M3x6_horn_knee_x4"]:
            upd(f"thanh_day-tay_quay[{cn}]", dist(rod_o, C_obj[cn]), beta)
        for kn in ["calf_v23", "foot_paw_TPU_dog", "bolt_M3x18_ISO4762_foot_v23", "pin_ISO7379_d4x16_M3_calf_through", "nut_M3_DIN439_thin_calf"]:
            for tn, to in T_obj.items():
                upd(f"cang[{kn}]-dui[{tn}]", dist(K_obj[kn], to), beta)
        # chạc vai (hệ vai -> hệ đùi): quét góc hông
        for hip in np.linspace(*HIP_RANGE, 17):
            Rh = Ry(hip)
            sh = obj(shoulder, Rh, Rh @ np.array([0, -ABAD_OFFSET, 0]) * 0 + Rh @ np.array([0, -ABAD_OFFSET, 0]))
            for cn, co in C_obj.items():
                upd(f"tay_quay[{cn}]-gia_vai", dist(co, sh), beta)
            upd("thanh_day-gia_vai", dist(rod_o, sh), beta)

    # lực: thanh đẩy chịu F = tau / (r sin(theta)), theta = beta + DELTA
    th = np.linspace(BETA_RANGE[0], BETA_RANGE[1], 200) + DELTA
    s_min = float(np.min(np.sin(th)))
    forces = {k: v / (R / 1000 * s_min) for k, v in TAU.items()}
    margin = math.degrees(min(BETA_RANGE[0] + DELTA, math.pi - (BETA_RANGE[1] + DELTA)))
    print(f"Biên tránh điểm chết: {margin:.1f} deg mỗi phía; sin(theta) nhỏ nhất {s_min:.3f}")
    for k, v in forces.items():
        print(f"Lực thanh đẩy lớn nhất ({k} N.m): {v:.0f} N")
    print(f"\nKhe hở nhỏ nhất (mm; âm = chồng lấn) trên hành trình gối {BETA_RANGE[0]:.2f}..{BETA_RANGE[1]:.2f} rad (+ hông -1.6..1.6 với giá vai):")
    for k, (v, b) in sorted(pairs_min.items(), key=lambda kv: kv[1][0]):
        flag = "  <-- CHẠM" if v < 0 else ("  <-- sát (< 0.5 mm)" if v < 0.5 else "")
        print(f"  {k:55s} {v:7.2f} mm  (gối {b:.2f} rad){flag}")
    res = {"dead_point_margin_deg": margin, "sin_theta_min": s_min, "rod_force_N": forces,
           "min_clearance_mm": {k: {"mm": round(v, 3), "beta_rad": round(float(b), 3)} for k, (v, b) in pairs_min.items()}}
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "knee_linkage_v2_3.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
