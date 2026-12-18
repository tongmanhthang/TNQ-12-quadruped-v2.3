"""Tính bền nhanh cho các chi tiết MỚI của CAD v2.3 (cơ cấu gối thanh đẩy, đùi/cẳng mới) - tính tay có hệ số an toàn.

Mọi tải lấy từ: giới hạn mô-men servo trong mô phỏng 1.79 N.m và mô-men kẹt servo 2.38 N.m [ước tính, config.py];
lực thanh đẩy F = tau / (r sin theta_min) với r = 22 mm, theta_min = 25.5 deg (scripts/check_knee_linkage.py).
Vật liệu [giá trị tham khảo thường gặp, KHÔNG phải số đo của mẫu thật - phải thử khi có phần cứng]:
  Al 6061-T6: chảy 276 MPa, E 69 GPa | thép bu lông 8.8: chảy 640 MPa, cắt ~0.58*640
  PETG in FDM (dọc lớp yếu nhất): bền kéo ~20 MPa, E ~1.5 GPa; ép mặt ~30 MPa
Kết quả: in bảng + results/strength_v2_3.json. Chạy: python 02_DESIGN/calc/linkage_strength_v2_3.py
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R, TH_MIN = 22.0, math.radians(25.5)
MAT = dict(al_y=276.0, al_E=69000.0, st_y=640.0, st_tau=0.58 * 640.0, petg_t=20.0, petg_E=1500.0, petg_bear=30.0)
rows = []


def add(part, case, value, unit, limit, note=""):
    sf = limit / value if value > 0 else float("inf")
    rows.append(dict(part=part, case=case, value=round(value, 2), unit=unit, limit=limit, SF=round(sf, 1), note=note))


for tau_name, tau in [("1.79 N.m (giới hạn mô phỏng)", 1.79), ("2.38 N.m (kẹt servo)", 2.38)]:
    F = tau / (R / 1000 * math.sin(TH_MIN))                     # N
    # thanh đẩy Al 6x2.5, dài 62 mm giữa 2 chốt, đầu R4 lỗ 4.1
    A_net = (8 - 4.1) * 2.5
    add("thanh đẩy Al 6061 6x2.5", f"kéo tại lỗ chốt, tau {tau_name}", F / A_net, "MPa", MAT["al_y"])
    I = 6 * 2.5 ** 3 / 12; Pcr = math.pi ** 2 * MAT["al_E"] * I / 62 ** 2
    add("thanh đẩy Al 6061 6x2.5", f"mất ổn định (Euler, 2 đầu khớp), tau {tau_name}", F, "N", round(Pcr), "Pcr Euler")
    # chốt vai ISO 7379 d4: công-xôn từ mặt giữa tay quay (u 5.75) tới mặt giữa thanh (u 8.75) = 3 mm
    Z = math.pi * 4 ** 3 / 32
    add("chốt vai ISO 7379 Ø4 (tay quay)", f"uốn công-xôn 3 mm, tau {tau_name}", F * 3.0 / Z, "MPa", MAT["st_y"], "cấp bền 8.8 [giả định]")
    add("chốt vai ISO 7379 Ø4", f"cắt 1 mặt, tau {tau_name}", F / (math.pi * 2 ** 2), "MPa", MAT["st_tau"])
    # tay quay Al 2.5 mm, rộng 8 mm: uốn trong mặt phẳng tại mép moay-ơ (r 5.5)
    M = tau * (R - 5.5) / R * 1000   # N.mm: lực vuông góc tay quay tau/R nhân cánh tay (R - 5.5)
    add("tay quay Al 6061 dày 2.5", f"uốn tại mép moay-ơ, tau {tau_name}", M / (2.5 * 8 ** 2 / 6), "MPa", MAT["al_y"])
    # chốt dưới (sau rà soát R2): bu lông vai Ø4 XUYÊN SUỐT cẳng 12 mm, lực thanh tại u 8.75, mặt cẳng u 6 -> tay đòn 2.75 mm trên vai Ø4
    add("chốt vai Ø4 xuyên cẳng", f"uốn công-xôn 2.75 mm, tau {tau_name}", F * 2.75 / Z, "MPa", MAT["st_y"])
    add("cẳng PETG - lỗ chốt xuyên Ø4 x 12", f"ép mặt (phân bố đều + mô-men), tau {tau_name}",
        F / (4.0 * 12.0) + 6 * F * (2.75 + 6) / (4.0 * 12.0 ** 2), "MPa", MAT["petg_bear"], "nên ép ống lót đồng Ø6/4")
    # 4 vít M3 bắt tay quay vào horn đĩa (vòng r 9 mm): cắt
    add("4 vít M3 tay quay-horn", f"cắt, tau {tau_name}", tau / (4 * 0.009) / (math.pi * 1.25 ** 2), "MPa", MAT["st_tau"], "đường kính chân ren ~2.5")
    # ổ bi gối (sau rà soát R3): trục gối dầm trên 2 ổ: ổ ngoài 635ZZ tâm u 15.5, ổ trong 625ZZ tâm u 39;
    # lực thanh F tại u 8.75, lực đất G = 40 N [ước tính đỉnh] tại u 0 (cả hai nằm ngoài nhịp -> ổ ngoài chịu > tổng lực)
    G = 40.0
    Ro = (F * (39 - 8.75) + G * (39 - 0)) / (39 - 15.5); Ri = Ro - F - G
    add("ổ ngoài 635ZZ gối", f"hướng kính (tĩnh học dầm), tau {tau_name}", Ro, "N", 1060.0, "C0r ~1.06 kN [catalogue tham khảo, cần đối chiếu]")
    add("ổ trong 625ZZ gối", f"hướng kính (ngược chiều), tau {tau_name}", abs(Ri), "N", 670.0, "C0r ~670 N [catalogue tham khảo]")

# đùi + cẳng PETG: uốn do mô-men khớp / lực đất
add("đùi PETG thân dưới 20.5 x 29 mm", "uốn do mô-men hông 1.79 N.m", 1790 / (29 * 20.5 ** 2 / 6), "MPa", MAT["petg_t"])
add("đùi PETG thân dưới", "nén do lực thanh đẩy 251 N", 251 / (20.5 * 29), "MPa", MAT["petg_t"])
add("cẳng PETG tại chốt (20 x 12)", "uốn dọc (mặt phẳng chân), mô-men gối 1.79 N.m -> M = 1.5 N.m", 1500 / (12 * 20 ** 2 / 6), "MPa", MAT["petg_t"])
add("cẳng PETG (20 x 12)", "uốn NGANG do lực bên 12 N ở bàn chân [ước tính: 0.3 x 40 N]", 12 * 130 / (20 * 12 ** 2 / 6), "MPa", MAT["petg_t"], "hướng yếu nhất")
I_l = 17 * 12 ** 3 / 12
defl = 12 * 130 ** 3 / (3 * MAT["petg_E"] * I_l)
rows.append(dict(part="cẳng PETG", case="độ võng ngang ở bàn chân, lực bên 12 N (công-xôn, tiết diện TB 17 x 12)", value=round(defl, 2),
                 unit="mm", limit=None, SF=None, note="ước tính; v2.2 tương đương (cẳng 14 mm)"))

w = max(len(r["part"]) for r in rows)
for r in rows:
    print(f"{r['part']:{w}s} | {r['case']:70s} | {r['value']:8.2f} {r['unit']:3s} | giới hạn {r['limit']} | SF {r['SF']} {r['note']}")
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results" / "strength_v2_3.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
