"""Kiểm các tư thế đặc biệt của TNQ-12 v2.3 (mesh Fusion v2.3): tự va chạm + phần nào chạm đất trước.

Tư thế (góc URDF, rad; giới hạn khớp lấy từ robotdog/config.py, gối v2.3: -2.20..-0.35):
  dung       : tư thế đứng huấn luyện (stand_pose)
  dung_cao   : chân duỗi gần thẳng (gối -0.35), bàn chân dưới hông -> thân cao nhất
  dung_rong  : abad ra 0.40 cả 4 chân (đứng chân choãi)
  ngoi       : chân sau gập hết (hông sau 1.60, gối sau -2.20), chân trước duỗi (hông 0, gối -0.35) -> "ngồi hết cỡ"
  nam        : gập hết 4 chân (hông trước -0.20, hông sau 1.60, gối -2.20) -> nằm sấp
  buoc_dai   : biên bước: chân trước hông -1.20 / chân sau hông 0 (một bên), gối -0.35
Cách tìm điểm chạm đất (sửa 16/12 chiều): chiếu mọi đỉnh mesh lên mặt phẳng dọc (x-z hệ thân); tìm góc chúi thân (pitch) để
đường đáy (bao lồi dưới) nằm ngang -> biết 2 điểm tựa trước/sau và phần nào thấp nhất. Bỏ qua động lực học.
Chạy: python scripts/check_postures.py  -> in bảng + results/postures_v2_3.json
"""
import json
from scipy.spatial import ConvexHull
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from check_collisions import Scene, all_pairs, LEGS, PARTS  # noqa: E402
from robotdog.kinematics import stand_pose  # noqa: E402

P = {
    "dung": stand_pose().tolist(),
    "dung_cao": [0, 0.175, -0.35] * 4,
    "dung_rong": [0.40, 0.6977, -1.2142, -0.40, 0.6977, -1.2142, 0.40, 0.6977, -1.2142, -0.40, 0.6977, -1.2142],
    "ngoi": [0, 0.0, -0.35, 0, 0.0, -0.35, 0, 1.60, -2.20, 0, 1.60, -2.20],
    "nam": [0, -0.20, -2.20, 0, -0.20, -2.20, 0, 1.60, -2.20, 0, 1.60, -2.20],
    "buoc_dai": [0, -1.20, -0.35, 0, 0.0, -0.35, 0, 1.60, -0.35, 0, 0.0, -0.35],
}
# thứ tự chân trong check_collisions.LEGS
def lowest_parts(S):
    """Tư thế tựa đất tĩnh trong mặt phẳng dọc (bỏ qua lăn ngang):
    chiếu mọi đỉnh mesh lên (x, z) thế giới, lấy bao lồi dưới; robot nằm yên trên cạnh bao lồi mà hình chiếu
    trọng tâm (subtree_com của base) rơi vào giữa 2 đầu cạnh. Trả về (pitch_deg, các link chạm, khoảng tựa mm, khe đáy thân mm).
    (Bản trước quét pitch bước 0.25 deg với dung sai 0.5 mm nên có thể bỏ sót cạnh tựa thật - sửa 16/12 chiều.)"""
    pts, lab = [], []
    for n in ["base"] + [f"{l}_{p}" for l in LEGS for p in PARTS]:
        v, _ = S.mesh[n]; b = S.m.body(n).id
        w = v @ S.d.xmat[b].reshape(3, 3).T + S.d.xpos[b] * 1000.0
        pts.append(w); lab += [n] * len(w)
    W = np.vstack(pts); lab = np.array(lab)
    P2 = W[:, [0, 2]]
    com = S.d.subtree_com[S.m.body("base").id] * 1000.0
    cx = com[0]
    H = P2[ConvexHull(P2).vertices]                # đỉnh bao lồi (ngược chiều kim đồng hồ)
    i0 = int(np.argmin(H[:, 0] + 1e-9 * H[:, 1])); i1 = int(np.argmax(H[:, 0] - 1e-9 * H[:, 1]))
    hull = [H[(i0 + k) % len(H)] for k in range((i1 - i0) % len(H) + 1)]   # nửa dưới: từ x nhỏ nhất tới x lớn nhất
    for a, b in zip(hull[:-1], hull[1:]):
        if a[0] <= cx <= b[0] and b[0] - a[0] > 1e-6:
            d = (b - a) / np.linalg.norm(b - a); nrm = np.array([-d[1], d[0]])   # pháp tuyến hướng lên
            h = (P2 - a) @ nrm                    # độ cao trên mặt đất khi robot nằm trên cạnh này
            low = h < 0.5
            th = math.atan2(d[1], d[0])
            base_gap = float(h[lab == "base"].min())
            return math.degrees(th), sorted(set(lab[low])), float(b[0] - a[0]), base_gap
    return None


def main():
    S = Scene(); out = {}
    for name, q in P.items():
        S.set_q(np.array(q))
        res = S.check(all_pairs())
        bad = [(a, b, k, round(v, 1)) for a, b, k, v in res if k != "khe_mm" or v < 0.5]
        near = [(a, b, round(v, 1)) for a, b, k, v in res if k == "khe_mm" and v >= 0.5]
        lp = lowest_parts(S)
        out[name] = {"q": q, "cham": bad, "sat_lt_KHE_MIN": near, "tua_dat": lp}
        print(f"\n[{name}] q = {np.round(q, 3).tolist()}")
        print("  va chạm/chồng lấn:", bad if bad else "không")
        print("  khe < ngưỡng (mm):", near if near else "không")
        if lp:
            print(f"  tựa đất: nghiêng thân {lp[0]:+.1f} deg, chạm đất: {lp[1]}, khoảng tựa dọc {lp[2]:.0f} mm, khe đáy thân {lp[3]:.0f} mm")
    (ROOT / "results" / "postures_v2_3.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
