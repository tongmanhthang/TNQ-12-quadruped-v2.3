"""Xuất toàn bộ dữ liệu CAD v2.3 từ Fusion (chạy trong Fusion qua API; Windows).

Đầu ra (đường dẫn trong repo):
  cad/v2_3/TNQ12_v2_3_assembly.step      lắp ráp, tư thế đứng (abad 0, hip -0.6977, gối 1.2142 rad theo dấu Fusion; stance_x_shift -12.9 mm)
  cad/v2_3/step_links/<link>.step        từng link, hệ toạ độ component (gốc tại khớp) - dùng cho bản vẽ 2D
  cad/v2_3/stl_print/<link>__<body>.stl  chi tiết in 3D (PETG/TPU), mm
  cad/v2_3/linkage_check_stl/*.stl       body chân FL cho scripts/check_knee_linkage.py
  cad/v2_3/body_manifest.json, body_counts.json, inertial_raw.json
  models/meshes_v2_3/<link>.stl          mesh hiển thị URDF/MJCF (đùi KHÔNG gồm tay quay/thanh đẩy/chốt/đai ốc của cơ cấu gối)
  cad/v2_3/TNQ12_v2_3.f3d                bản Fusion (không cần lưu document)
Không lưu document Fusion. Thư mục tạm _body_stl bị xoá sau khi gộp.
Trước khi xuất: áp vật liệu theo cad/v2_3/material_map.json (D-055: Fusion đặt lại vật liệu của body
tạo bằng Base Feature về Steel mỗi khi recompute -> khối lượng/quán tính sai nếu không áp lại).
Chạy trong Fusion: exec(open(<ROOT>/cad/tools/export_v2_3_fusion.py, encoding='utf-8').read()); run('')
"""
import adsk.core, adsk.fusion, os, json, shutil, struct

ROOT = r'E:\file_dowl\thuctapcs_dogrobot\robot_dog\tnq12'
CAD = os.path.join(ROOT, 'cad', 'v2_3')
MESH = os.path.join(ROOT, 'models', 'meshes_v2_3')
EXCL = ('horn_disc_25T_knee', 'knee_crank_plate_Al_2.5', 'screw_M3x6_horn_knee_x4', 'knee_link_rod_Al_6x2.5',
        'pin_ISO7379_d4_M3_crank', 'nut_M3_DIN439_thin_crank')   # quay theo góc gối -> không gắn cứng với đùi (D-051)


def pose(d):
    J = {j.name: j for j in d.rootComponent.asBuiltJoints}
    for leg in ['FL', 'FR', 'RL', 'RR']:
        J[leg + '_abad'].jointMotion.rotationValue = 0.0
        J[leg + '_hip'].jointMotion.rotationValue = -0.6977
        J[leg + '_knee'].jointMotion.rotationValue = 1.2142


def apply_materials(d):
    app = adsk.core.Application.get()
    mp = json.load(open(os.path.join(CAD, 'material_map.json'), encoding='utf-8'))['map']
    def find(name):
        m = d.materials.itemByName(name)
        if m: return m
        for lib in app.materialLibraries:
            m = lib.materials.itemByName(name)
            if m: return m
    miss = []
    for comp, bodies in mp.items():
        C = d.allComponents.itemByName(comp)
        for bn, mn in bodies.items():
            b = C.bRepBodies.itemByName(bn) if C else None; m = find(mn)
            if b is None or m is None: miss.append((comp, bn)); continue
            if b.material.name != mn: b.material = m
    unmapped = [(c.name, b.name) for c in d.allComponents for b in c.bRepBodies if b.name not in mp.get(c.name, {})]
    return miss, unmapped


def run(_context: str):
    d = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct)
    em = d.exportManager; r = d.rootComponent
    miss, unmapped = apply_materials(d)
    if miss or unmapped:
        print('DUNG: material_map thieu/thua', miss, unmapped); return
    tmp = os.path.join(CAD, '_body_stl')
    for sub in ['step_links', 'stl_print', 'images', 'drawings', 'linkage_check_stl']:
        os.makedirs(os.path.join(CAD, sub), exist_ok=True)
    os.makedirs(tmp, exist_ok=True); os.makedirs(MESH, exist_ok=True)
    man, counts, ine, links = [], {}, {}, {}
    for o in r.occurrences:
        c = o.component
        em.execute(em.createSTEPExportOptions(os.path.join(CAD, 'step_links', c.name + '.step'), c))
        counts[c.name] = c.bRepBodies.count
        for b in c.bRepBodies:
            mname = b.material.name
            printed = ('PETG' in mname) or ('TPU' in mname)
            pp = b.physicalProperties
            man.append(dict(component=c.name, body=b.name, material=mname, volume_mm3=round(b.volume * 1000, 1),
                            mass_g=round(pp.mass * 1000, 2), lumps=b.lumps.count, printed=printed))
            fn = os.path.join(tmp, c.name + '__' + b.name.replace(' ', '_').replace('(', '').replace(')', '') + '.stl')
            so = em.createSTLExportOptions(b, fn)
            so.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementMedium; so.isBinaryFormat = True
            em.execute(so)
            if printed:
                shutil.copyfile(fn, os.path.join(CAD, 'stl_print', os.path.basename(fn)))
            if c.name in ('FL_thigh', 'FL_calf'):
                shutil.copyfile(fn, os.path.join(CAD, 'linkage_check_stl', os.path.basename(fn)))
            if not (c.name.endswith('_thigh') and b.name in EXCL):
                links.setdefault(c.name, []).append(fn)
        pp = c.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy)
        res = pp.getXYZMomentsOfInertia(); cm = pp.centerOfMass
        ine[c.name] = dict(mass=pp.mass, com_cm=[cm.x, cm.y, cm.z], raw_origin_kgcm2=list(res[1:]))
    for link, fns in links.items():
        data = b''; n = 0
        for f in fns:
            bb = open(f, 'rb').read(); k = struct.unpack('<I', bb[80:84])[0]; data += bb[84:84 + 50 * k]; n += k
        hdr = ('TNQ-12 CAD v2.3 link %s (mm, he component)' % link).encode()[:80].ljust(80, b' ')
        open(os.path.join(MESH, link + '.stl'), 'wb').write(hdr + struct.pack('<I', n) + data)
    json.dump(man, open(os.path.join(CAD, 'body_manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(dict(bodies_fusion=sum(counts.values()), per_component=counts), open(os.path.join(CAD, 'body_counts.json'), 'w'), indent=1)
    json.dump(ine, open(os.path.join(CAD, 'inertial_raw.json'), 'w'), indent=1)
    shutil.rmtree(tmp)
    pose(d)
    em.execute(em.createSTEPExportOptions(os.path.join(CAD, 'TNQ12_v2_3_assembly.step'), r))
    em.execute(em.createFusionArchiveExportOptions(os.path.join(CAD, 'TNQ12_v2_3.f3d')))
    print('bodies', sum(counts.values()), counts)
