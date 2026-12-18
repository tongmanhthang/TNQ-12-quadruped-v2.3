"""Sinh mô hình robot từ CÙNG MỘT bộ thông số CAD:
  robotdog/config.py        : vị trí khớp, chiều dài link, giới hạn khớp, servo
  models/inertial_cad_v2_3.json : khối lượng, trọng tâm, tensor quán tính TỪ FUSION (CAD v2.3)
  models/meshes_v2_3/*.stl  : mesh hiển thị (visual) xuất từ Fusion, gốc tại khớp, đơn vị mm
                              (mesh đùi KHÔNG gồm tay quay + thanh đẩy vì chúng chuyển động theo gối; khối lượng của
                               chúng VẪN nằm trong quán tính đùi - xấp xỉ, ~7 g/chân)

Đầu ra:
  models/tnq12.urdf  - URDF (Windows xem/kiểm tra; Ubuntu dùng cho ROS/Isaac nếu cần)
  models/tnq12.xml   - MJCF cho MuJoCo (mô phỏng + huấn luyện) — "bản tương đương": servo gối đặt tại khớp gối (tỉ lệ 1:1)
  models/scene.xml      - sàn + ánh sáng
  models/tnq12_linkage.xml + scene_linkage.xml - (16/12, D-060) bản phụ có cơ cấu gối VÒNG KÍN: servo gối trên đùi
                         (z -58) quay tay quay r 22 -> thanh đẩy 62 mm -> chốt trên cẳng, khép vòng bằng equality connect;
                         khối lượng tay quay + thanh đẩy tách khỏi đùi. Cần models/linkage_v2_3.json (scripts/linkage_parts.py);
                         thiếu file đó thì bỏ qua bản phụ.

Phân biệt 3 loại dữ liệu của mỗi link:
  visual    = mesh CAD (đẹp, nhiều tam giác, KHÔNG dùng va chạm)
  collision = khối đơn giản bám theo CAD (hộp thân, hộp đùi, capsule cẳng, cầu bàn chân) -> mô phỏng nhanh, ổn định
  inertial  = khối lượng/trọng tâm/quán tính tính từ CAD có gán vật liệu (không đặt tuỳ tiện)

Chạy: python scripts/gen_model.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from robotdog.config import CFG, joint_limits  # noqa: E402
from robotdog.kinematics import stand_pose  # noqa: E402

MODELS = ROOT / "models"
MESH_SUB = "meshes_v2_3"   # CAD v2.3 (16/12/2026); meshes_v2_2 giữ lại để so sánh; bản cũ hơn ở nhánh Git luu_tru_ban_cu
INERTIAL = "inertial_cad_v2_3.json"
F = lambda *v: " ".join(f"{x:.6g}" for x in v)  # noqa: E731

# --- hình va chạm, kích thước lấy từ CAD (mm -> m), hệ toạ độ link ---
# base: hộp thân 176x114 mm, z -42..+46 (gồm nắp); đầu 21x64x60 mm; 2 dầm keel 14 mm rộng, đáy z -54 mm
# [D-059, 16/12] hộp thân theo D-057: z -50..+46 (trước: -42..+46, chưa cập nhật khi thân sâu thêm 8 mm)
COL_BASE = [("box", (0.0, 0.0, -0.002), (0.176, 0.114, 0.096)),
            ("box", (0.1595, 0.0, 0.012), (0.021, 0.064, 0.060)),
            ("box", (0.0915, 0.0, -0.048), (0.103, 0.014, 0.012)),
            ("box", (-0.0915, 0.0, -0.048), (0.103, 0.014, 0.012))]
# đùi v2.3 (chân trái; chân phải lật dấu y): 2 hộp
#   hộp servo trên: x -17.7..13.5, y -54..-10, z -84..+16   (40 mm hộp servo + moay-ơ hông)
#   thân dưới     : x -12.5..12.5, y -41.5..-12.5, z -133..-84 (29 mm = 2/3 bản v2.2)
# (tay quay + thanh đẩy nằm ở y -10..-4.5, KHÔNG đưa vào va chạm - xem CAD_AUDIT_v2_3 §4)
COL_THIGH = [("box", (-0.0021, -0.032, -0.034), (0.0312, 0.044, 0.100)),
             ("box", (0.0, -0.027, -0.1085), (0.025, 0.029, 0.049))]
# cẳng: capsule bán kính 10 mm từ z -8 tới -118 mm
# bàn chân (D-059, 16/12): cầu R = foot_contact_radius (R25, mặt đế lăn của ủng TPU D-054), tâm = tâm bàn chân (0, 0, -130 mm)
#   + foot_contact_offset (10 mm) theo phương thẳng đứng LÊN ở tư thế đứng, biểu diễn trong hệ cẳng -> điểm chạm đất lúc đứng
#   trùng điểm chạm của cầu tương đương R15 cũ. Trước D-059: cầu R15 (foot_radius) tại (0, 0, -130 mm).
COL_CALF_R, COL_CALF_Z = 0.010, (-0.008, -0.118)


def foot_contact_center(cfg, leg):
    """Tâm cầu va chạm bàn chân trong hệ cẳng (m). Hướng thẳng đứng lên ở tư thế đứng, trong hệ cẳng = Ry(hip+knee)^T e_z."""
    import numpy as np
    q0 = stand_pose(cfg)
    i = cfg.leg_names.index(leg)
    th = q0[3 * i + 1] + q0[3 * i + 2]           # abad = 0 lúc đứng -> cẳng chỉ xoay quanh y
    up = np.array([-np.sin(th), 0.0, np.cos(th)])
    return np.array([0.0, 0.0, -cfg.tibia]) + cfg.foot_contact_offset * up


def load_vis_groups():
    p = MODELS / MESH_SUB / "vis" / "vis_groups.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def load_linkage():
    p = MODELS / "linkage_v2_3.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _mirror_inertial(com, I, s):
    """Đối xứng qua mặt phẳng xz khi s = -1 (chân phải): đổi dấu y, ixy, iyz."""
    import numpy as np
    com, I = np.array(com, float), np.array(I, float)
    if s < 0:
        M = np.diag([1.0, -1.0, 1.0])
        com, I = M @ com, M @ I @ M
    return com, I


def _inertial_full(mass, com, I):
    return (f'<inertial pos="{F(*com)}" mass="{mass:.6g}" '
            f'fullinertia="{F(I[0][0], I[1][1], I[2][2], I[0][1], I[0][2], I[1][2])}"/>')


def thigh_minus_linkage(d, LK, s):
    """Quán tính đùi sau khi tách tay quay + thanh đẩy (tư thế CAD) — dùng cho bản vòng kín."""
    import numpy as np
    sub = LK["subtract_from_thigh"]
    S1, J = _mirror_inertial(sub["S1"], sub["J_origin"], s)
    m, c = d["mass"], np.array(d["com"])
    Ic = np.array([[d["ixx"], d["ixy"], d["ixz"]], [d["ixy"], d["iyy"], d["iyz"]], [d["ixz"], d["iyz"], d["izz"]]])
    J_full = Ic + m * (c @ c * np.eye(3) - np.outer(c, c))
    m2 = m - sub["mass"]
    c2 = (m * c - S1) / m2
    J2 = J_full - J
    I2 = J2 - m2 * (c2 @ c2 * np.eye(3) - np.outer(c2, c2))
    return m2, c2, I2


def _approx_inertial(cfg):
    """Dự phòng khi chưa có file CAD (vd. nghiên cứu phương án trong 02_DESIGN): khối hộp/thanh từ config."""
    def box(m, sx, sy, sz):
        return dict(mass=m, com=[0, 0, 0], ixx=m / 12 * (sy**2 + sz**2), iyy=m / 12 * (sx**2 + sz**2),
                    izz=m / 12 * (sx**2 + sy**2), ixy=0, ixz=0, iyz=0)
    d = {"base": box(cfg.body_mass - cfg.wiring_fastener_mass, *cfg.body_size)}
    for leg in cfg.leg_names:
        d[f"{leg}_shoulder"] = box(cfg.shoulder_mass, 0.04, 0.04, 0.05)
        t = box(cfg.femur_mass, 0.028, 0.044, cfg.femur); t["com"] = [0, 0, -cfg.femur * 0.5]
        c = box(cfg.tibia_mass, 0.02, 0.012, cfg.tibia); c["com"] = [0, 0, -cfg.tibia * 0.4]
        d[f"{leg}_thigh"], d[f"{leg}_calf"] = t, c
    return d


def _shift(T, m, r):
    """Cộng m*(|r|^2 I - r r^T) vào tensor (quy ước tensor: ixy = -sum m x y)."""
    r2 = sum(v * v for v in r)
    keys = {(0, 0): "ixx", (1, 1): "iyy", (2, 2): "izz", (0, 1): "ixy", (0, 2): "ixz", (1, 2): "iyz"}
    for (a, b), k in keys.items():
        T[k] += m * ((r2 if a == b else 0.0) - r[a] * r[b])


def load_inertial(cfg=CFG):
    p = MODELS / INERTIAL
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else _approx_inertial(cfg)
    # Phụ cấp dây điện + vít + đai ốc [ước tính] = khối điểm tại gốc thân. Gộp vào base, dời trọng tâm,
    # chuyển tensor về trọng tâm mới bằng định lý trục song song.
    extra = cfg.wiring_fastener_mass
    b = d["base"]
    m0, c0 = b["mass"], list(b["com"])
    m1 = m0 + extra
    c1 = [m0 * c / m1 for c in c0]
    _shift(b, m0, [c0[i] - c1[i] for i in range(3)])
    _shift(b, extra, [0.0 - c1[i] for i in range(3)])
    b.update(mass=m1, com=c1)
    return d


def inertial_xml_mj(d):
    return (f'<inertial pos="{F(*d["com"])}" mass="{d["mass"]:.6g}" '
            f'fullinertia="{F(d["ixx"], d["iyy"], d["izz"], d["ixy"], d["ixz"], d["iyz"])}"/>')


def inertial_xml_urdf(d):
    return (f'<inertial><origin xyz="{F(*d["com"])}" rpy="0 0 0"/><mass value="{d["mass"]:.6g}"/>'
            f'<inertia ixx="{d["ixx"]:.6g}" iyy="{d["iyy"]:.6g}" izz="{d["izz"]:.6g}" '
            f'ixy="{d["ixy"]:.6g}" ixz="{d["ixz"]:.6g}" iyz="{d["iyz"]:.6g}"/></inertial>')


def links(cfg):
    return ["base"] + [f"{l}_{p}" for l in cfg.leg_names for p in ("shoulder", "thigh", "calf")]


# ------------------------------------------------------------------ MJCF
def mjcf(cfg=CFG, linkage=False) -> str:
    INE = load_inertial()
    LK = load_linkage() if linkage else None
    tl = cfg.servo.torque_limit
    q0 = stand_pose(cfg)
    base_z = cfg.stand_height + cfg.foot_radius
    use_mesh = all((MODELS / MESH_SUB / f"{n}.stl").exists() for n in links(cfg))
    meshes = "\n".join(f'    <mesh name="{n}" file="{MESH_SUB}/{n}.stl" scale="0.001 0.001 0.001"/>' for n in links(cfg)) if use_mesh else ""
    if linkage:
        meshes += "\n" + "\n".join(f'    <mesh name="{n}_{sd}" file="{MESH_SUB}/{n}_{sd}.stl" scale="0.001 0.001 0.001"/>'
                                    for n in ("knee_crank", "knee_rod") for sd in ("FL", "FR"))
    _mat = lambda n: "teal" if n.endswith("shoulder") else "graphite" if n.endswith("calf") else "shell"  # noqa: E731  màu như CAD
    vis = (lambda n: f'<geom class="visual" mesh="{n}" material="{_mat(n)}"/>') if use_mesh else (lambda n: "")
    # (16/12, LỆNH 1 mục 1c) hình theo từng body CAD, gộp theo nhóm màu (scripts/split_visual_meshes.py). Chỉ là hình:
    # class visual = contype/conaffinity 0, density 0, body có <inertial> riêng -> không đổi khối lượng/va chạm.
    VG = load_vis_groups()
    vis_mats = ""
    if VG is not None:
        def vis(n):  # noqa: F811
            return "\n            ".join(f'<geom class="visual" mesh="{n}__{g}" material="vis_{g}"/>'
                                         for g in VG["links"][n] if not (linkage and g == "linkage"))
        meshes += "\n" + "\n".join(f'    <mesh name="{n}__{g}" file="{MESH_SUB}/{v["file"]}" scale="0.001 0.001 0.001"/>'
                                    for n, gs in VG["links"].items() for g, v in gs.items()
                                    if not (linkage and g == "linkage"))
        cols = dict(VG["colors"], linkage=VG["colors"]["silver"])
        _spec = {"tpu": ' specular="0.1" shininess="0.2"', "petg": ' specular="0.2" shininess="0.3"',
                 "servo": ' specular="0.2" shininess="0.3"'}
        vis_mats = "\n".join(f'    <material name="vis_{g}" rgba="{F(*c)} 1"{_spec.get(g, "")}/>' for g, c in cols.items())
    legs_xml = []
    for leg in cfg.leg_names:
        s = cfg.side(leg)
        hp = cfg.hip_pos(leg)
        d, l1, l2, r = cfg.abad_offset, cfg.femur, cfg.tibia, cfg.foot_radius
        ab, hi, kn = joint_limits("abad", leg), joint_limits("hip", leg), joint_limits("knee", leg)
        fc = foot_contact_center(cfg, leg)
        rc = cfg.foot_contact_radius
        thigh_ine = inertial_xml_mj(INE[f'{leg}_thigh'])
        knee_joint = f'<joint name="{leg}_knee" axis="0 1 0" range="{F(*kn)}" class="servo"/>'
        linkage_xml = ""
        if linkage:
            g = LK["geometry_m"]
            m2, c2, I2 = thigh_minus_linkage(INE[f'{leg}_thigh'], LK, s)
            thigh_ine = _inertial_full(m2, c2, I2)
            # khớp gối thành ổ bi bị động; đặc tính servo (damping/armature/ma sát) chuyển sang khớp tay quay
            knee_joint = f'<joint name="{leg}_knee" axis="0 1 0" range="{F(*kn)}" damping="0" armature="0" frictionloss="0"/>'
            cc, Ic = _mirror_inertial(LK["crank"]["com"], LK["crank"]["inertia_c"], s)
            cr, Ir = _mirror_inertial(LK["rod"]["com"], LK["rod"]["inertia_c"], s)
            sd = "FL" if s > 0 else "FR"
            linkage_xml = f"""
          <body name="{leg}_knee_crank" pos="{F(*g['servo_axis'])}">
            {_inertial_full(LK['crank']['mass'], cc, Ic)}
            <joint name="{leg}_knee_servo" axis="0 1 0" range="{F(*kn)}" class="servo"/>
            <geom class="visual" mesh="knee_crank_{sd}" material="silver"/>
            <body name="{leg}_knee_rod" pos="{F(*g['crank_pin_local'])}">
              {_inertial_full(LK['rod']['mass'], cr, Ir)}
              <joint name="{leg}_knee_rod" axis="0 1 0" damping="0" armature="0" frictionloss="0"/>
              <geom class="visual" mesh="knee_rod_{sd}" material="silver"/>
            </body>
          </body>"""
        thigh_cols = "\n          ".join(
            f'<geom name="{leg}_thigh_col{i}" class="limbcol" type="box" pos="{F(p[0], s*p[1], p[2])}" size="{F(*(v/2 for v in sz))}"/>'
            for i, (_, p, sz) in enumerate(COL_THIGH))
        legs_xml.append(f"""
      <body name="{leg}_shoulder" pos="{F(*hp)}">
        {inertial_xml_mj(INE[f'{leg}_shoulder'])}
        <joint name="{leg}_abad" axis="1 0 0" range="{F(*ab)}" class="servo"/>
        {vis(f"{leg}_shoulder")}
        <body name="{leg}_thigh" pos="0 {s*d:.4f} 0">
          {thigh_ine}
          <joint name="{leg}_hip" axis="0 1 0" range="{F(*hi)}" class="servo"/>
          {vis(f"{leg}_thigh")}
          {thigh_cols}
          <body name="{leg}_calf" pos="0 0 {-l1:.4f}">
            {inertial_xml_mj(INE[f'{leg}_calf'])}
            {knee_joint}
            {vis(f"{leg}_calf")}
            <geom name="{leg}_calf_col" class="limbcol" type="capsule" fromto="0 0 {COL_CALF_Z[0]} 0 0 {COL_CALF_Z[1]}" size="{COL_CALF_R}"/>
            <geom name="{leg}_foot" class="foot" type="sphere" size="{rc}" pos="{F(*fc)}" group="3"/>
            <site name="{leg}_foot_site" pos="0 0 {-l2:.4f}" size="{r + 0.004:.4f}" group="4"/>
            <site name="{leg}_foot_contact_site" pos="{F(*fc)}" size="{rc + 0.004:.4f}" group="4"/>
          </body>{linkage_xml}
        </body>
      </body>""")
    acts = "\n".join(f'    <position name="{leg}_{j}_act" joint="{leg}_{j}{"_servo" if linkage and j == "knee" else ""}" class="servo"/>'
                     for leg in cfg.leg_names for j in ("abad", "hip", "knee"))
    touch = "\n".join(f'    <touch name="{leg}_touch" site="{leg}_foot_contact_site"/>' for leg in cfg.leg_names)
    eq = ""
    key_q = list(q0)
    if linkage:
        g = LK["geometry_m"]
        eq = "  <equality>\n" + "\n".join(
            f'    <connect name="{leg}_knee_loop" body1="{leg}_knee_rod" body2="{leg}_calf" '
            f'anchor="0 {cfg.side(leg) * g["y_rod"]:.5f} {-g["rod_len"]:.4f}" solref="0.004 1" solimp="0.999 0.9999 0.0001"/>'
            for leg in cfg.leg_names) + "\n  </equality>"
        key_q = []
        for i in range(4):
            a, h, k = q0[3 * i:3 * i + 3]
            key_q += [a, h, k, k, -k]          # abad, hip, knee, tay quay (= knee, 1:1), thanh đẩy (song song đùi)
    base_cols = "\n".join(f'      <geom name="base_col{i}" class="limbcol" type="box" pos="{F(*p)}" size="{F(*(v/2 for v in s_))}"/>'
                          for i, (_, p, s_) in enumerate(COL_BASE))
    return f"""<!-- TỰ SINH bởi scripts/gen_model.py (CAD TNQ-12 v2.3{', bản gối vòng kín D-060' if linkage else ''}). Đừng sửa tay: sửa config / CAD rồi chạy lại. -->
<mujoco model="{cfg.name}{'_linkage' if linkage else ''}">
  <compiler angle="radian" autolimits="true"/>
  <option timestep="0.002" integrator="implicitfast"/>
  <default>
    <default class="servo">
      <!-- Servo DS3225-class: giới hạn mô-men = {cfg.servo.derate:.0%} mô-men kẹt {cfg.servo.stall_torque:.2f} N.m = {tl:.2f} N.m.
           damping ~ hãm sức phản điện động; armature ~ quán tính rotor qua hộp số 275:1 [ước tính]. -->
      <joint damping="0.3" armature="0.01" frictionloss="0.05"/>
      <position kp="30" forcerange="{-tl:.3f} {tl:.3f}"/>
    </default>
    <default class="visual"><geom type="mesh" contype="0" conaffinity="0" group="2" density="0" material="shell"/></default>
    <default class="limbcol"><geom contype="2" conaffinity="3" group="3" density="0" rgba="1 0 0 0.3"/></default>
    <default class="foot"><geom contype="2" conaffinity="3" friction="{cfg.foot_friction} 0.02 0.01" condim="3" rgba="0.1 0.1 0.1 1" density="0"/></default>
  </default>
  <asset>
    <material name="shell" rgba="0.92 0.92 0.90 1"/>
    <material name="graphite" rgba="0.19 0.20 0.21 1"/>
    <material name="teal" rgba="0.0 0.59 0.63 1"/>
    <material name="silver" rgba="0.75 0.76 0.78 1"/>
{vis_mats}
{meshes}
  </asset>
  <worldbody>
    <body name="base" pos="0 0 {base_z:.4f}">
      <freejoint name="root"/>
      {inertial_xml_mj(INE['base'])}
      {vis("base")}
{base_cols}
      <site name="imu" pos="0.016 0 -0.008" size="0.01"/>
{''.join(legs_xml)}
    </body>
  </worldbody>
{eq}
  <actuator>
{acts}
  </actuator>
  <sensor>
    <gyro name="gyro" site="imu"/>
    <accelerometer name="accel" site="imu"/>
    <framequat name="base_quat" objtype="site" objname="imu"/>
    <velocimeter name="base_linvel" site="imu"/>
{touch}
  </sensor>
  <keyframe>
    <key name="stand" qpos="{F(0, 0, base_z, 1, 0, 0, 0, *key_q)}" ctrl="{F(*q0)}"/>
  </keyframe>
</mujoco>
"""


SCENE = """<mujoco model="tnq12_scene">
  <include file="tnq12.xml"/>
  <statistic center="0 0 0.15" extent="0.8"/>
  <visual>
    <headlight diffuse="0.6 0.6 0.6" ambient="0.3 0.3 0.3" specular="0 0 0"/>
    <global azimuth="140" elevation="-20" offwidth="1280" offheight="720"/>
  </visual>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.3 0.5 0.7" rgb2="0 0 0" width="512" height="3072"/>
    <texture type="2d" name="grid" builtin="checker" mark="edge" rgb1="0.2 0.3 0.4" rgb2="0.1 0.2 0.3" markrgb="0.8 0.8 0.8" width="300" height="300"/>
    <material name="grid" texture="grid" texuniform="true" texrepeat="5 5" reflectance="0.1"/>
  </asset>
  <worldbody>
    <light pos="0 0 3" dir="0 0 -1" directional="true"/>
    <geom name="floor" size="0 0 0.05" type="plane" material="grid" contype="1" conaffinity="3" friction="1 0.02 0.01"/>
  </worldbody>
</mujoco>
"""


# ------------------------------------------------------------------ URDF
def urdf(cfg=CFG) -> str:
    INE = load_inertial()
    tl, vmax = cfg.servo.torque_limit, cfg.servo.max_speed

    def vis(link, color):
        return (f'<visual><geometry><mesh filename="{MESH_SUB}/{link}.stl" scale="0.001 0.001 0.001"/></geometry>'
                f'<material name="{color}"/></visual>')

    def box_col(p, s):
        return f'<collision><origin xyz="{F(*p)}"/><geometry><box size="{F(*s)}"/></geometry></collision>'

    def joint(name, parent, child, xyz, axis, lim):
        return (f'<joint name="{name}" type="revolute"><parent link="{parent}"/><child link="{child}"/>'
                f'<origin xyz="{F(*xyz)}" rpy="0 0 0"/><axis xyz="{axis}"/>'
                f'<limit lower="{lim[0]}" upper="{lim[1]}" effort="{tl:.3f}" velocity="{vmax:.2f}"/>'
                f'<dynamics damping="0.3" friction="0.05"/></joint>')

    out = ['<?xml version="1.0"?>',
           '<!-- TỰ SINH bởi scripts/gen_model.py từ robotdog/config.py + models/inertial_cad_v2_3.json (CAD TNQ-12 v2.3). -->',
           f'<robot name="{cfg.name}">',
           '  <mujoco><compiler discardvisual="false" fusestatic="false"/></mujoco>',
           '  <material name="white"><color rgba="0.92 0.92 0.90 1"/></material>',
           '  <material name="graphite"><color rgba="0.19 0.20 0.21 1"/></material>',
           '  <material name="teal"><color rgba="0.0 0.59 0.63 1"/></material>',
           f'  <link name="base">{inertial_xml_urdf(INE["base"])}{vis("base", "white")}'
           + "".join(box_col(p, s) for _, p, s in COL_BASE) + '</link>']
    for leg in cfg.leg_names:
        s, hp = cfg.side(leg), cfg.hip_pos(leg)
        d, l1, l2, r = cfg.abad_offset, cfg.femur, cfg.tibia, cfg.foot_radius
        zc = sum(COL_CALF_Z) / 2
        out += [
            f'  <link name="{leg}_shoulder">{inertial_xml_urdf(INE[leg + "_shoulder"])}{vis(leg + "_shoulder", "teal")}</link>',
            '  ' + joint(f"{leg}_abad", "base", f"{leg}_shoulder", hp, "1 0 0", joint_limits("abad", leg)),
            f'  <link name="{leg}_thigh">{inertial_xml_urdf(INE[leg + "_thigh"])}{vis(leg + "_thigh", "white")}'
            + "".join(box_col((p[0], s * p[1], p[2]), sz) for _, p, sz in COL_THIGH) + '</link>',
            '  ' + joint(f"{leg}_hip", f"{leg}_shoulder", f"{leg}_thigh", (0, s * d, 0), "0 1 0", joint_limits("hip", leg)),
            f'  <link name="{leg}_calf">{inertial_xml_urdf(INE[leg + "_calf"])}{vis(leg + "_calf", "graphite")}'
            f'<collision><origin xyz="0 0 {zc:.4f}"/><geometry><cylinder radius="{COL_CALF_R}" length="{abs(COL_CALF_Z[1]-COL_CALF_Z[0]):.4f}"/></geometry></collision>'
            f'<collision><origin xyz="{F(*foot_contact_center(cfg, leg))}"/><geometry><sphere radius="{cfg.foot_contact_radius}"/></geometry></collision></link>',
            '  ' + joint(f"{leg}_knee", f"{leg}_thigh", f"{leg}_calf", (0, 0, -l1), "0 1 0", joint_limits("knee", leg)),
            f'  <link name="{leg}_foot"><inertial><mass value="0.001"/><inertia ixx="1e-8" iyy="1e-8" izz="1e-8" ixy="0" ixz="0" iyz="0"/></inertial></link>',
            f'  <joint name="{leg}_foot_fixed" type="fixed"><parent link="{leg}_calf"/><child link="{leg}_foot"/><origin xyz="0 0 {-l2:.4f}"/></joint>',
        ]
    out.append("</robot>\n")
    return "\n".join(out)


def main():
    MODELS.mkdir(exist_ok=True)
    (MODELS / "tnq12.xml").write_text(mjcf(), encoding="utf-8", newline="\n")
    (MODELS / "scene.xml").write_text(SCENE, encoding="utf-8", newline="\n")
    (MODELS / "tnq12.urdf").write_text(urdf(), encoding="utf-8", newline="\n")
    if load_linkage() is not None:
        (MODELS / "tnq12_linkage.xml").write_text(mjcf(linkage=True), encoding="utf-8", newline="\n")
        (MODELS / "scene_linkage.xml").write_text(SCENE.replace("tnq12.xml", "tnq12_linkage.xml"), encoding="utf-8", newline="\n")
        print("Đã sinh bản gối vòng kín models/tnq12_linkage.xml + scene_linkage.xml (D-060)")
    ine = load_inertial()
    tot = sum(v["mass"] for k, v in ine.items() if not k.startswith("_"))
    print(f"Đã sinh models/ (CAD v2.3): khối lượng URDF {tot:.3f} kg (CAD {tot - CFG.wiring_fastener_mass:.3f} + dây/vít "
          f"{CFG.wiring_fastener_mass:.2f}), giới hạn mô-men servo trong mô phỏng {CFG.servo.torque_limit:.2f} N.m")


if __name__ == "__main__":
    main()
