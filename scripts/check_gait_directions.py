"""Kiểm hình học dáng đi trot theo 4 hướng + quay, với bàn chân ủng thật (D-054) — KHÔNG phải mô phỏng động lực học.

Lệnh (hệ thân): tiến/lùi vx = ±0.10, ±0.15 m/s; trái/phải vy = ±0.05 m/s (và ±0.10 để thấy giới hạn); quay wz = ±0.5 rad/s;
chéo (0.10, ±0.05). Giới hạn đi ngang do abad vào trong chân trước 0.06 rad (D-036): |vy| ≤ 0.05 m/s (0.08 rad -> 0.07 m/s).
Mỗi lệnh 80 pha của 1 chu kỳ (TrotGait mặc định 1.5 Hz, duty 0.6, nhấc 20 mm), mesh v2.3 có bàn chân ủng.
Kiểm:
  1. IK với tới + nằm trong giới hạn khớp (feet_to_joints).
  2. Tự va chạm / khe < 1.5 mm giữa mọi cặp (Scene của check_collisions).
  3. Bàn chân thật so với cầu R15 trong mô phỏng: mặt đất = đáy cầu R15 khi đứng. Chân CHỐNG: điểm thấp nhất của
     mesh cẳng+bàn chân phải ≈ đáy cầu (lệch = sai khác mô phỏng-thật). Chân ĐÁ (swing): khe bàn chân thật - đất > 0
     (không quẹt đất) — báo khe nhỏ nhất ở giữa pha đá.
  4. Ổn định tĩnh (tham khảo): khoảng cách có dấu từ hình chiếu trọng tâm tới đa giác chống (dương = bên trong).
     Trot là dáng đi ổn định ĐỘNG: ở pha 2 chân chéo, đa giác suy biến thành đoạn thẳng nên biên tĩnh ≤ 0 là bình
     thường; chỉ pha 4 chân chạm mới có ý nghĩa tĩnh. Ổn định thật phải kiểm bằng mô phỏng động lực học (Ubuntu, HOP_THU).
Không xét thân nghiêng/rung, trượt, độ lún TPU.
Chạy: python scripts/check_gait_directions.py -> bảng + results/gait_directions_v2_3.json
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from check_collisions import Scene, all_pairs, LEGS  # noqa: E402
from robotdog.config import CFG  # noqa: E402
from robotdog.gait import TrotGait, TROT_OFFSETS  # noqa: E402
from robotdog.kinematics import feet_to_joints, stand_pose  # noqa: E402

CMDS = {
    "tien_0.10": (0.10, 0.0, 0.0), "tien_0.15": (0.15, 0.0, 0.0),
    "lui_0.10": (-0.10, 0.0, 0.0), "lui_0.15": (-0.15, 0.0, 0.0),
    "trai_0.05": (0.0, 0.05, 0.0), "phai_0.05": (0.0, -0.05, 0.0),
    "trai_0.10_vuot": (0.0, 0.10, 0.0), "phai_0.10_vuot": (0.0, -0.10, 0.0),   # vượt giới hạn abad vào trong 0.06 (D-036)
    "quay_trai_0.5": (0.0, 0.0, 0.5), "quay_phai_0.5": (0.0, 0.0, -0.5),
    "cheo_trai": (0.10, 0.05, 0.0), "cheo_phai": (0.10, -0.05, 0.0),
}
N = 80


def signed_margin(pt, poly):
    """Khoảng cách có dấu (mm) từ pt tới đa giác lồi poly (n,2); dương = bên trong. n = 2 -> đoạn thẳng (<= 0)."""
    if len(poly) < 3:
        a, b = poly[0], poly[-1]
        ab = b - a; t = np.clip((pt - a) @ ab / max(ab @ ab, 1e-12), 0, 1)
        return -float(np.linalg.norm(pt - (a + t * ab)))
    c = poly.mean(0)
    ang = np.arctan2(poly[:, 1] - c[1], poly[:, 0] - c[0]); P = poly[np.argsort(ang)]
    d, seg = [], []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        e = b - a; n = np.array([-e[1], e[0]]) / np.linalg.norm(e)    # pháp tuyến trong (đa giác ngược kim)
        d.append((pt - a) @ n)
        t = np.clip((pt - a) @ e / (e @ e), 0, 1); seg.append(np.linalg.norm(pt - (a + t * e)))
    d = np.array(d)
    return float(d.min()) if (d >= 0).all() else -float(min(seg))


def main():
    S = Scene(); g = TrotGait()
    r_mm = CFG.foot_radius * 1000.0
    S.set_q(stand_pose())
    site = {l: S.m.site(f"{l}_foot_site").id for l in LEGS}
    ground = float(np.mean([S.d.site_xpos[site[l]][2] * 1000.0 - r_mm for l in LEGS]))
    out = {}
    for name, cmd in CMDS.items():
        n_ik, n_hit, dev, swing_gap, margins4, margins_all, qmin, qmax = 0, 0, [], [], [], [], None, None
        for ph in np.linspace(0, 1, N, endpoint=False):
            q, ok = feet_to_joints(g.feet(ph, cmd))
            n_ik += (not ok)
            S.set_q(q)
            n_hit += bool(S.check(all_pairs()))
            qmin = q.copy() if qmin is None else np.minimum(qmin, q); qmax = q.copy() if qmax is None else np.maximum(qmax, q)
            stance_pts = []
            for i, l in enumerate(LEGS):
                v, _ = S.mesh[f"{l}_calf"]; b = S.m.body(f"{l}_calf").id
                w = v @ S.d.xmat[b].reshape(3, 3).T + S.d.xpos[b] * 1000.0
                low = float(w[:, 2].min()) - ground                 # đáy bàn chân thật so với đất
                sph = S.d.site_xpos[site[l]][2] * 1000.0 - r_mm - ground   # đáy cầu R15 mô phỏng so với đất
                lph = (ph + TROT_OFFSETS[i]) % 1.0
                if lph < g.p.duty:
                    dev.append(low - sph)
                    stance_pts.append(S.d.site_xpos[site[l]][:2] * 1000.0)
                else:
                    s = (lph - g.p.duty) / (1 - g.p.duty)
                    if 0.15 < s < 0.85:
                        swing_gap.append(low)
            com = S.d.subtree_com[S.m.body("base").id][:2] * 1000.0
            m = signed_margin(com, np.array(stance_pts))
            margins_all.append(m)
            if len(stance_pts) == 4:
                margins4.append(m)
        res = dict(cmd=cmd, ik_loi=n_ik, pha_va_cham=n_hit,
                   lech_chan_chong_mm=[round(min(dev), 2), round(max(dev), 2)],
                   khe_chan_da_nho_nhat_mm=round(min(swing_gap), 1),
                   bien_tinh_pha_4_chan_mm=round(min(margins4), 1) if margins4 else None,
                   ti_le_chu_ky_trong_tam_trong_da_giac=round(float(np.mean(np.array(margins_all) > 0)), 2),
                   q_min=np.round(qmin, 3).tolist(), q_max=np.round(qmax, 3).tolist())
        out[name] = res
        print(f"{name:14s} cmd={cmd}  IK lỗi {n_ik}/{N}  va chạm {n_hit}/{N}  chân chống lệch {res['lech_chan_chong_mm']} mm  "
              f"khe chân đá ≥ {res['khe_chan_da_nho_nhat_mm']} mm  biên tĩnh pha 4 chân ≥ {res['bien_tinh_pha_4_chan_mm']} mm  "
              f"trọng tâm trong đa giác {res['ti_le_chu_ky_trong_tam_trong_da_giac'] * 100:.0f} % chu kỳ")
    p = ROOT / "results" / "gait_directions_v2_3.json"
    p.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("Đã ghi", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
