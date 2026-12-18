"""CAD v2.3 - sửa theo rà soát độc lập (v2_3_2026-12-16/INDEPENDENT_REVIEW_v2_3.md R1, R2, R3, R4), chạy trong Fusion qua API.
R1: thêm horn đĩa nhôm 25T Ø25 x 3 (u 7..10) + tay quay PHẲNG nhôm 2.5 mm (u 4.5..7) bắt 4 vít M3 vào horn; giới hạn gối
    -2.25 rad để horn không chạm thanh đẩy (D-052).
R2: chốt dưới = bu lông vai Ø4 XUYÊN SUỐT cẳng (đầu ở mặt ngoài cẳng), đai ốc mỏng M3 phía trong thanh đẩy.
R3: ổ gối ngoài 625ZZ -> 635ZZ (5 x 19 x 6).  R4: ống đệm trong giữa 2 ổ gối (8/5.1 x 18).
Chỉ thêm feature cuối timeline; không lưu document.
"""
import adsk.core, adsk.fusion, math
P = adsk.core.Point3D.create; V = adsk.core.Vector3D.create
MM = 0.1; ZS = -58.0; R = 22.0; TH = 1.23 + 0.0958; DL = 0.0958


def run(_context: str):
    d = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct)
    tm = adsk.fusion.TemporaryBRepManager.get()
    up = (R * math.sin(TH), ZS - R * math.cos(TH)); lc = (R * math.sin(DL), -R * math.cos(DL))
    out = []
    for leg in ['FL', 'FR', 'RL', 'RR']:
        sg = -1.0 if leg[1] == 'L' else 1.0
        Y = lambda u: sg * u * MM
        cyl = lambda x, z, r, u0, u1: tm.createCylinderOrCone(P(x * MM, Y(u0), z * MM), r * MM, P(x * MM, Y(u1), z * MM), r * MM)

        def uni(*bs):
            a = bs[0]
            for b in bs[1:]: tm.booleanOperation(a, b, adsk.fusion.BooleanTypes.UnionBooleanType)
            return a

        def sub(a, *bs):
            for b in bs: tm.booleanOperation(a, b, adsk.fusion.BooleanTypes.DifferenceBooleanType)
            return a

        def ring(x, z, ro, ri, u0, u1): return sub(cyl(x, z, ro, u0, u1), cyl(x, z, ri, u0 - 1, u1 + 1))

        def plate(xa, za, xb, zb, w, u0, u1):
            L = math.hypot(xb - xa, zb - za); ux, uz = (xb - xa) / L, (zb - za) / L
            ob = adsk.core.OrientedBoundingBox3D.create(P((xa + xb) / 2 * MM, Y((u0 + u1) / 2), (za + zb) / 2 * MM), V(ux, 0, uz), V(0, 1, 0), L * MM, abs(u1 - u0) * MM, w * MM)
            return tm.createBox(ob)

        def body_tool(comp, tools, name):
            bf = comp.features.baseFeatures.add(); bf.name = name; bf.startEdit()
            for t in tools: comp.bRepBodies.add(t, bf)
            bf.finishEdit()
            return [bf.bodies.item(i) for i in range(bf.bodies.count)]

        def cut(comp, target, tools, name):
            tc = adsk.core.ObjectCollection.create()
            for t in tools: tc.add(t)
            ci = comp.features.combineFeatures.createInput(comp.bRepBodies.itemByName(target), tc)
            ci.operation = adsk.fusion.FeatureOperations.CutFeatureOperation; ci.isKeepToolBodies = True
            comp.features.combineFeatures.add(ci).name = name

        T = d.allComponents.itemByName(leg + '_thigh'); C = d.allComponents.itemByName(leg + '_calf')
        al = T.bRepBodies.itemByName('hip_horn_25T').material
        st = T.bRepBodies.itemByName('dowel_pin_5x14_ISO8734_hip').material
        for comp, n in [(T, 'knee_crank_Al_r22'), (T, 'bearing_625ZZ_knee_outer'), (C, 'pin_ISO7379_d4_M3_calf')]:
            comp.features.removeFeatures.add(comp.bRepBodies.itemByName(n)).name = 'v23r_remove_' + n
        # lỗ vít horn: 4 lỗ trên vòng r 9 (PCD 18 [CHƯA XÁC NHẬN horn thật]) xoay theo hướng tay quay
        ang = [TH + k * math.pi / 2 for k in range(4)]
        hp = [(9 * math.sin(a), ZS - 9 * math.cos(a)) for a in ang]
        horn = sub(cyl(0, ZS, 12.5, 7, 10), cyl(0, ZS, 1.6, 6, 11), *[cyl(x, z, 1.25, 6, 11) for x, z in hp])
        crank = uni(cyl(0, ZS, 12.5, 4.5, 7), plate(0, ZS, up[0], up[1], 8, 4.5, 7), cyl(up[0], up[1], 4.5, 4.5, 7))
        sub(crank, cyl(up[0], up[1], 2.05, 4, 8), cyl(0, ZS, 3.0, 4, 8), *[cyl(x, z, 1.6, 4, 8) for x, z in hp])
        screws = uni(*[uni(cyl(x, z, 1.25, 4.5, 9.5), cyl(x, z, 2.75, 3.0, 4.5)) for x, z in hp])
        parts = [('horn_disc_25T_knee', horn, al), ('knee_crank_plate_Al_2.5', crank, al), ('screw_M3x6_horn_knee_x4', screws, st),
                 ('bearing_635ZZ_knee_outer', ring(0, -120, 9.5, 2.5, 12.5, 18.5), st),
                 ('spacer_8x5.1x18_knee_between_bearings', ring(0, -120, 4.0, 2.55, 18.5, 36.5), st)]
        bs = body_tool(T, [p[1] for p in parts], 'v23r_knee_parts')
        for b, (n, _, m) in zip(bs, parts): b.name = n; b.material = m
        tools = body_tool(T, [cyl(0, -120, 9.5, 12.0, 18.5), cyl(0, -120, 4.5, 18.0, 37.0)], 'v23r_knee_bore_tools')
        for tgt in ['femur_v23_outer', 'femur_v23_inner']:
            cut(T, tgt, tools, 'v23r_bore_' + tgt)
        for t in tools: T.features.removeFeatures.add(t).name = 'v23r_tool_cleanup'
        # cẳng: lỗ chốt xuyên Ø4.1 + chốt vai xuyên suốt
        ct = body_tool(C, [cyl(lc[0], lc[1], 2.05, -8, 8)], 'v23r_calf_pin_tool')
        cut(C, 'calf_v23', ct, 'v23r_calf_pin_through')
        for t in ct: C.features.removeFeatures.add(t).name = 'v23r_tool_cleanup'
        pin = uni(cyl(lc[0], lc[1], 3.5, -7.8, -6.0), cyl(lc[0], lc[1], 2.0, -6.0, 10.1), cyl(lc[0], lc[1], 1.5, 10.1, 11.8))
        nut = ring(lc[0], lc[1], 2.75, 1.5, 10.1, 11.9)
        bs = body_tool(C, [pin, nut], 'v23r_calf_pin_through_parts')
        bs[0].name = 'pin_ISO7379_d4x16_M3_calf_through'; bs[1].name = 'nut_M3_DIN439_thin_calf'
        for b in bs: b.material = st
        out.append((leg, T.bRepBodies.count, C.bRepBodies.count,
                    round(sum(b.physicalProperties.mass for b in T.bRepBodies) * 1000, 1), round(sum(b.physicalProperties.mass for b in C.bRepBodies) * 1000, 1)))
    print(out, d.timeline.count)
