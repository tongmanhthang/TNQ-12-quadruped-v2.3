"""Bàn chân TPU dạng ủng (D-054, 16/12/2026 chiều) — chạy trong Fusion qua API (Windows).

Thay đệm cầu R15 (D-046) ở 4 component *_calf bằng body `foot_paw_TPU_dog` + bu lông M3x18 + đai ốc nylock M3.
Đã chạy một lần trên document "quadruped-hound robot" (base feature `v23p_foot_paw` ở mỗi cẳng). Chạy lại sẽ XOÁ
base feature `v23p_foot_paw` cũ rồi tạo lại (rollTo + deleteMe) -> Fusion tính lại timeline và đặt lại vật liệu của
mọi body tạo bằng Base Feature về Steel (D-055). Sau khi chạy PHẢI chạy export_v2_3_fusion.py (tự áp lại
cad/v2_3/material_map.json) rồi mới đọc khối lượng.

Hình học (hệ component cẳng, mm; chân trái sg = -1: y = sg * u, u dương = phía trong):
  c0 = (0, 0, -130)  tâm cầu R15 cũ = tâm bàn chân trong URDF (foot_radius 0.015 giữ nguyên)
  phi = 0.5165 rad   góc cẳng khi đứng (hip 0.6977, knee -1.2142 URDF)
  dn = (-sin phi, 0, -cos phi)  hướng xuống đất khi đứng;  tg = (cos phi, 0, -sin phi)  hướng tới trước
  Đế lăn: mặt cầu R25, tâm c1 = c0 - 10 dn  -> điểm chạm đất khi đứng = c0 + 15 dn (TRÙNG cầu R15 cũ)
  Thân: ellipsoid bán trục 18 (tg) x 17 (y) x 11 (dn), tâm c0 + 5.5 dn + 6 tg, giao cầu R25
        hợp nón cụt R15 (z -134) -> R10 (z -108) quanh trục cẳng (cổ ủng), cũng giao cầu R25
  Rãnh bám: 1 rãnh ngang 2 x 4 tại s = +6 mm (s = cung trên R25, dương = mũi), 2 rãnh dọc 1.6 x 4 dài 19 tại
            y = ±5.5 quanh s = +15 (chia 3 đệm ngón), 2 vi rãnh ngang 1.2 x 2.4 tại s = -3.5, -7.5 (gót).
            Điểm chạm khi đứng (s = 0) không nằm trên rãnh.
  Khoét: thân cẳng calf_v23 (lắp ôm), lỗ Ø3.2 xuyên tại z -123, lỗ bậc Ø5.8 đầu bu lông u -18…-6,
         hốc Ø6.2 đai ốc u 6…18 (đầu bu lông và đai ốc tựa thẳng lên mặt PETG của cẳng ở u = ∓6, không ép TPU).
  Bu lông ISO 4762 M3x18: đầu u -9…-6, thân u -6…12;  đai ốc DIN 985 M3 (cao 4): u 6…10.
"""
import adsk.core, adsk.fusion, math

P = adsk.core.Point3D.create; V = adsk.core.Vector3D.create
MM = 0.1
PHI = -(0.6977 - 1.2142)


def run(_context: str):
    app = adsk.core.Application.get(); d = adsk.fusion.Design.cast(app.activeProduct)
    tm = adsk.fusion.TemporaryBRepManager.get()
    dn = (-math.sin(PHI), 0.0, -math.cos(PHI)); tg = (-dn[2], 0.0, dn[0])
    c0 = (0.0, 0.0, -130.0); c1 = tuple(c0[i] - 10.0 * dn[i] for i in range(3))
    ce = tuple(c0[i] + 5.5 * dn[i] + 6.0 * tg[i] for i in range(3))
    U = adsk.fusion.BooleanTypes.UnionBooleanType; S = adsk.fusion.BooleanTypes.DifferenceBooleanType
    I = adsk.fusion.BooleanTypes.IntersectionBooleanType

    def op(a, b, t): tm.booleanOperation(a, b, t); return a
    def pt(p): return P(p[0] * MM, p[1] * MM, p[2] * MM)

    def onroll(s):
        a = s / 25.0
        n = (dn[0] * math.cos(a) + tg[0] * math.sin(a), 0.0, dn[2] * math.cos(a) + tg[2] * math.sin(a))
        return tuple(c1[i] + 25.0 * n[i] for i in range(3)), (-n[2], 0.0, n[0])

    for leg in ['FL', 'FR', 'RL', 'RR']:
        C = d.allComponents.itemByName(leg + '_calf'); sg = -1.0 if leg[1] == 'L' else 1.0
        for f in list(C.features.baseFeatures):
            if f.name == 'v23p_foot_paw':
                f.timelineObject.rollTo(False); f.deleteMe()
        d.timeline.moveToEnd()

        def cyly(x, z, r, u0, u1):
            return tm.createCylinderOrCone(P(x * MM, sg * u0 * MM, z * MM), r * MM, P(x * MM, sg * u1 * MM, z * MM), r * MM)

        e = tm.createSphere(P(0, 0, 0), 1.0); m = adsk.core.Matrix3D.create()
        m.setWithCoordinateSystem(pt(ce), V(18 * MM * tg[0], 0, 18 * MM * tg[2]), V(0, 17 * MM, 0),
                                  V(-11 * MM * dn[0], 0, -11 * MM * dn[2]))
        tm.transform(e, m)
        op(e, tm.createSphere(pt(c1), 25 * MM), I)
        cone = tm.createCylinderOrCone(P(0, 0, -134 * MM), 15 * MM, P(0, 0, -108 * MM), 10 * MM)
        op(cone, tm.createSphere(pt(c1), 25 * MM), I)
        op(e, cone, U)
        boxes = []
        p, t = onroll(6.0); boxes.append((p, t, 2.0, 40.0, 4.0))
        for yy in (-5.5, 5.5):
            p, t = onroll(15.0); boxes.append(((p[0], yy, p[2]), t, 19.0, 1.6, 4.0))
        for s in (-3.5, -7.5):
            p, t = onroll(s); boxes.append((p, t, 1.2, 40.0, 2.4))
        for (p, t, L, W, H) in boxes:
            op(e, tm.createBox(adsk.core.OrientedBoundingBox3D.create(pt(p), V(*t), V(0, 1, 0), L * MM, W * MM, H * MM)), S)
        op(e, tm.copy(C.bRepBodies.itemByName('calf_v23')), S)
        for t_ in [cyly(0, -123, 1.6, -18, 18), cyly(0, -123, 2.9, -18, -6.0), cyly(0, -123, 3.1, 6.0, 18)]:
            op(e, t_, S)
        bolt = op(cyly(0, -123, 1.5, -6, 12), cyly(0, -123, 2.75, -9, -6), U)
        nut = op(cyly(0, -123, 2.75, 6, 10), cyly(0, -123, 1.5, 5.5, 10.5), S)
        bf = C.features.baseFeatures.add(); bf.name = 'v23p_foot_paw'; bf.startEdit()
        for b in (e, bolt, nut):
            C.bRepBodies.add(b, bf)
        bf.finishEdit()
        for i, b in enumerate(bf.bodies):
            b.name = ['foot_paw_TPU_dog', 'bolt_M3x18_ISO4762_foot_v23', 'nut_M3_nylock_DIN985_foot_v23'][i]
    print('xong 4 ban chan; chay tiep export_v2_3_fusion.py de ap vat lieu (D-055)')
