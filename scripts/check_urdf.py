"""Kiểm tra tự động URDF (mục 7 master prompt). Chạy: python scripts/check_urdf.py [models/tnq12.urdf]

Kiểm tra:
 1. XML hợp lệ, có đúng 1 link gốc (base)
 2. Không thiếu link/joint, không có vòng lặp (cây)
 3. Đúng 12 joint revolute + tên đúng quy ước, trục đúng (abad: x, hip/knee: y)
 4. Giới hạn khớp, effort, velocity > 0
 5. Mesh tồn tại đúng đường dẫn
 6. Khối lượng > 0, tensor quán tính xác định dương và thoả bất đẳng thức tam giác
 7. Tổng khối lượng khớp config
 8. FK của URDF (MuJoCo) trùng FK Python (robotdog/kinematics.py)
 9. Điều khiển từng khớp độc lập: đặt 1 khớp, chỉ link con của nó di chuyển
Kết quả in PASS/FAIL từng mục; mã thoát 0 nếu tất cả PASS.
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from robotdog.config import CFG, JOINT_LIMITS, joint_limits  # noqa: E402
from robotdog.kinematics import leg_fk, stand_pose  # noqa: E402

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "models" / "tnq12.urdf"
    tree = ET.parse(path)
    r = tree.getroot()
    links = {l.get("name"): l for l in r.findall("link")}
    joints = r.findall("joint")
    children = [j.find("child").get("link") for j in joints]
    parents = [j.find("parent").get("link") for j in joints]
    roots = [l for l in links if l not in children]
    check("1. XML hợp lệ, 1 link gốc", roots == ["base"], f"gốc = {roots}")
    missing = [x for x in set(children + parents) if x not in links]
    check("2a. Không thiếu link", not missing, str(missing))
    check("2b. Cây không vòng lặp (mỗi link có ≤1 cha)", len(children) == len(set(children)) and len(joints) == len(links) - 1)
    rev = [j for j in joints if j.get("type") == "revolute"]
    names = sorted(j.get("name") for j in rev)
    expect = sorted(f"{l}_{k}" for l in CFG.leg_names for k in ("abad", "hip", "knee"))
    check("3a. Đúng 12 joint revolute, đúng tên", names == expect, f"{len(rev)} joint")
    bad_axis = []
    for j in rev:
        ax = np.array([float(v) for v in j.find("axis").get("xyz").split()])
        want = np.array([1, 0, 0]) if j.get("name").endswith("abad") else np.array([0, 1, 0])
        if not np.allclose(ax, want):
            bad_axis.append(j.get("name"))
    check("3b. Trục đúng (abad=x, hip/knee=y)", not bad_axis, str(bad_axis))
    bad_lim = []
    for j in rev:
        lim = j.find("limit")
        lo, hi, eff, vel = (float(lim.get(k)) for k in ("lower", "upper", "effort", "velocity"))
        leg, kind = j.get("name").split("_")[:2]
        want_lim = joint_limits(kind, leg)
        if not (lo < hi and eff > 0 and vel > 0 and np.allclose((lo, hi), want_lim)):
            bad_lim.append(j.get("name"))
    check("4. Giới hạn khớp/effort/velocity hợp lệ, khớp config", not bad_lim, str(bad_lim))
    meshes = [m.get("filename") for m in r.iter("mesh")]
    missing_m = [m for m in meshes if not (path.parent / m).exists()]
    check("5. Mesh tồn tại", not missing_m and len(meshes) > 0, f"{len(meshes)} mesh, thiếu {missing_m}")
    bad_in, total = [], 0.0
    for n, l in links.items():
        ine = l.find("inertial")
        if ine is None:
            continue
        m = float(ine.find("mass").get("value"))
        total += m
        I = ine.find("inertia")
        Ixx, Iyy, Izz, Ixy, Ixz, Iyz = (float(I.get(k)) for k in ("ixx", "iyy", "izz", "ixy", "ixz", "iyz"))
        T = np.array([[Ixx, Ixy, Ixz], [Ixy, Iyy, Iyz], [Ixz, Iyz, Izz]])
        ev = np.linalg.eigvalsh(T)
        tri = ev[0] + ev[1] >= ev[2] * (1 - 1e-6)
        if m <= 0 or ev.min() <= 0 or not tri:
            bad_in.append(n)
    check("6. Khối lượng > 0, quán tính xác định dương + bất đẳng thức tam giác", not bad_in, str(bad_in))
    check("7. Tổng khối lượng khớp config", abs(total - CFG.total_mass) < 0.02, f"URDF {total:.3f} kg, config {CFG.total_mass:.3f} kg")
    import mujoco
    mdl = mujoco.MjModel.from_xml_path(str(path))
    d = mujoco.MjData(mdl)
    q = stand_pose()
    for i, leg in enumerate(CFG.leg_names):
        for k, jn in enumerate(("abad", "hip", "knee")):
            d.qpos[mdl.joint(f"{leg}_{jn}").qposadr[0]] = q[3 * i + k]
    mujoco.mj_kinematics(mdl, d)
    err = max(np.linalg.norm(d.xpos[mdl.body(f"{l}_foot").id] - (CFG.hip_pos(l) + leg_fk(q[3 * i:3 * i + 3], CFG.side(l))))
              for i, l in enumerate(CFG.leg_names))
    check("8. FK URDF trùng FK Python (tư thế đứng)", err < 1e-6, f"sai số {err*1000:.2e} mm")
    ok9 = True
    for jn in names:
        d.qpos[:] = 0
        mujoco.mj_kinematics(mdl, d)
        before = d.xpos.copy()
        d.qpos[mdl.joint(jn).qposadr[0]] = 0.3
        mujoco.mj_kinematics(mdl, d)
        moved = {mdl.body(b).name for b in range(mdl.nbody) if np.linalg.norm(d.xpos[b] - before[b]) > 1e-9}
        leg, kind = jn.split("_")
        allowed = {"abad": {f"{leg}_thigh", f"{leg}_calf", f"{leg}_foot", f"{leg}_shoulder"},
                   "hip": {f"{leg}_calf", f"{leg}_foot", f"{leg}_thigh"},
                   "knee": {f"{leg}_foot", f"{leg}_calf"}}[kind]
        if not moved or not moved <= allowed:
            ok9 = False
    check("9. Mỗi khớp điều khiển độc lập (chỉ link con di chuyển)", ok9)
    print(f"\nTỔNG: {sum(RESULTS)}/{len(RESULTS)} PASS")
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
