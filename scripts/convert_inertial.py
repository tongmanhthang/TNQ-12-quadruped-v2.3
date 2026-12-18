"""Đổi khối lượng/quán tính xuất từ Fusion (cad/<ver>/inertial_raw.json, quanh GỐC component, kg.cm2)
sang dạng gen_model dùng (models/inertial_cad_<ver>.json: com theo m, tensor quanh TRỌNG TÂM, kg.m2).
Thứ tự Fusion getXYZMomentsOfInertia: xx, yy, zz, xy, yz, xz (quy ước tensor, ixy = -sum m x y).
Định lý trục song song: J_com = J_goc - m (|c|^2 I - c c^T).
Chạy: python scripts/convert_inertial.py [v2_3]
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VER = sys.argv[1] if len(sys.argv) > 1 else "v2_3"
NOTE = ("CAD v2.3 (16/12/2026: servo gối dời lên + tay quay/thanh đẩy hình bình hành, đùi cong mỏng, cẳng cong, bàn chân TPU dạng ủng D-054 (16/12 chiều), "
        "linh kiện điện tử thật). Link frame = component frame (m). com in link frame; inertia about COM (kg m2), tensor convention "
        "(ixy=-sum m x y). Từ Fusion getPhysicalProperties(High). Đùi GỒM tay quay + thanh đẩy + chốt + đai ốc (gộp cứng ở góc gối "
        "đứng, ~6 g/chân - xấp xỉ). Excludes wiring/fasteners allowance (added in gen_model).")


def main():
    raw = json.loads((ROOT / "cad" / VER / "inertial_raw.json").read_text(encoding="utf-8"))
    out = {"_note": NOTE}
    for k, v in raw.items():
        m = v["mass"]; c = np.array(v["com_cm"]) / 100
        xx, yy, zz, xy, yz, xz = (np.array(v["raw_origin_kgcm2"]) * 1e-4).tolist()
        Jo = np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]])
        Jc = Jo - m * (c @ c * np.eye(3) - np.outer(c, c))
        e = np.linalg.eigvalsh(Jc)
        assert e.min() > 0 and e[0] + e[1] >= e[2] * 0.999, (k, e)
        out[k] = dict(mass=m, com=c.tolist(), ixx=Jc[0, 0], iyy=Jc[1, 1], izz=Jc[2, 2], ixy=Jc[0, 1], ixz=Jc[0, 2], iyz=Jc[1, 2])
    p = ROOT / "models" / f"inertial_cad_{VER}.json"
    p.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"Đã ghi {p.relative_to(ROOT)}: tổng {sum(v['mass'] for k, v in out.items() if not k.startswith('_')):.4f} kg")


if __name__ == "__main__":
    main()
