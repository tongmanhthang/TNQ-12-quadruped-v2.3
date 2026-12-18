"""Quét va chạm + khe hở hình học CAD theo góc khớp (không phải mô phỏng động lực học).

Cách làm
  - Mesh từng link = STL xuất từ Fusion (models/meshes_v2_3, mm, hệ link = hệ component).
  - Vị trí/hướng link ở mỗi bộ góc khớp lấy từ MuJoCo (mj_kinematics trên models/scene.xml) = đúng chuỗi động học huấn luyện.
  - Cặp link KỀ NHAU qua 1 khớp (thân-vai, vai-đùi, đùi-cẳng) chạm nhau có chủ ý ở mặt horn/ổ bi -> chỉ kiểm
    CHỒNG LẤN thể tích (giao Boolean manifold3d) > 1 mm^3.
  - Cặp KHÔNG kề nhau (thân-đùi, thân-cẳng, vai-cẳng, chân-chân) -> kiểm KHE HỞ nhỏ nhất (python-fcl) >= KHE_MIN = 1.5 mm.
    Điểm gần nhất thân-đùi trước nằm cách trục abad ~41 mm (khe giảm 0.41 mm mỗi 0.01 rad) -> độ rơ servo 1° [ước tính]
    làm khe đổi ~0.7 mm; 1.5 mm ~ 2 lần mức đó.

Các phép quét
  A. Tư thế đứng: mọi cặp.
  B. Lưới mịn từng chân trong giới hạn của chân đó: abad 5 mức x hip 9 mức x knee 5 mức = 225 tư thế/chân (900).
  C. Chân trước - chân sau cùng bên: hip trước 4 mức (nửa sau hành trình) x hip sau 4 mức (nửa trước) x gối 3 x 3 = 144/bên.
     Không dùng để đặt giới hạn: cần quy tắc phối hợp chân trong firmware (ghi trong CAD_AUDIT).
  D. Trot nền 0.1 / 0.15 m/s, 40 mẫu/chu kỳ.
  E. Trot 0.15 m/s + lệnh ngang/xoay + nhiễu bàn chân ±30 mm (mô phỏng phần dư RL), 400 mẫu ngẫu nhiên (seed 0).
  --limits : tìm góc abad VÀO TRONG lớn nhất (bước 0.01 rad) cho mỗi chân sao cho thân-đùi/thân-cẳng giữ >= KHE_MIN
             trên lưới hip 13 x knee 7.

Chạy:  python scripts/check_collisions.py [--limits]
"""
from __future__ import annotations

import argparse
import csv
import itertools
import sys
from pathlib import Path

import fcl
import manifold3d as mf
import mujoco
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from robotdog.config import CFG, joint_limits  # noqa: E402
from robotdog.gait import TrotGait  # noqa: E402
from robotdog.kinematics import feet_to_joints, stand_pose  # noqa: E402

NGUONG = 1.0   # mm^3
KHE_MIN = 1.5  # mm
MESH = ROOT / "models" / "meshes_v2_3"   # CAD v2.3 (meshes_v2_2: bản trước)
LEGS = CFG.leg_names
PARTS = ("shoulder", "thigh", "calf")
ADJ = {("base", f"{l}_shoulder") for l in LEGS} | {(f"{l}_shoulder", f"{l}_thigh") for l in LEGS} | \
      {(f"{l}_thigh", f"{l}_calf") for l in LEGS}


def adjacent(a, b):
    return (a, b) in ADJ or (b, a) in ADJ


class Scene:
    def __init__(self):
        self.m = mujoco.MjModel.from_xml_path(str(ROOT / "models" / "scene.xml"))
        self.d = mujoco.MjData(self.m)
        self.qadr = {self.m.joint(i).name: self.m.jnt_qposadr[i] for i in range(self.m.njnt)}
        self.mesh, self.obj = {}, {}
        for n in ["base"] + [f"{l}_{p}" for l in LEGS for p in PARTS]:
            t = trimesh.load(MESH / f"{n}.stl")
            t.merge_vertices()
            v, f = np.asarray(t.vertices, float), np.asarray(t.faces, np.int64)
            self.mesh[n] = (v, f.astype(np.uint32))
            bvh = fcl.BVHModel()
            bvh.beginModel(len(v), len(f))
            bvh.addSubModel(v, f)
            bvh.endModel()
            self.obj[n] = fcl.CollisionObject(bvh, fcl.Transform())

    def set_q(self, q12):
        self.d.qpos[:] = 0
        self.d.qpos[2] = 0.3
        self.d.qpos[3] = 1.0
        for i, leg in enumerate(LEGS):
            for j, k in enumerate(("abad", "hip", "knee")):
                self.d.qpos[self.qadr[f"{leg}_{k}"]] = q12[3 * i + j]
        mujoco.mj_kinematics(self.m, self.d)
        for n, o in self.obj.items():
            b = self.m.body(n).id
            o.setTransform(fcl.Transform(self.d.xmat[b].reshape(3, 3).copy(), self.d.xpos[b] * 1000.0))

    def overlap(self, a, b):
        out = []
        for n in (a, b):
            v, f = self.mesh[n]
            bid = self.m.body(n).id
            w = v @ self.d.xmat[bid].reshape(3, 3).T + self.d.xpos[bid] * 1000.0
            out.append(mf.Manifold(mf.Mesh(vert_properties=w.astype(np.float32), tri_verts=f)))
        return (out[0] ^ out[1]).volume()

    def gap(self, a, b):
        r = fcl.DistanceResult()
        return fcl.distance(self.obj[a], self.obj[b], fcl.DistanceRequest(), r)

    def check(self, pairs):
        """Trả về danh sách (a, b, loại, giá trị): 'chong_lan' mm^3 (cặp kề) hoặc 'khe' mm (cặp không kề, < KHE_MIN)."""
        res = []
        for a, b in pairs:
            if adjacent(a, b):
                c = fcl.CollisionResult()
                if fcl.collide(self.obj[a], self.obj[b], fcl.CollisionRequest(), c):
                    v = self.overlap(a, b)
                    if v > NGUONG:
                        res.append((a, b, "chong_lan_mm3", v))
            else:
                g = self.gap(a, b)
                if g < KHE_MIN:
                    if g <= 0:
                        v = self.overlap(a, b)
                        res.append((a, b, "cham_mm3" if v > NGUONG else "khe_mm", v if v > NGUONG else 0.0))
                    else:
                        res.append((a, b, "khe_mm", g))
        return res


def leg_pairs(leg):
    return list(itertools.combinations(["base"] + [f"{leg}_{p}" for p in PARTS], 2))


def all_pairs():
    return list(itertools.combinations(["base"] + [f"{l}_{p}" for l in LEGS for p in PARTS], 2))


def find_abad_in_limits(S):
    q0 = stand_pose()
    out = {}
    for i, leg in enumerate(LEGS):
        sgn = -1.0 if leg[1] == "L" else 1.0          # "vào trong" = abad âm ở chân trái, dương ở chân phải
        hip = np.linspace(*joint_limits("hip", leg), 13)
        kn = np.linspace(*joint_limits("knee", leg), 7)
        best, worst = 0.0, None
        for a_in in np.arange(0.01, 0.161, 0.01):
            gmin = 1e9
            for qh, qk in itertools.product(hip, kn):
                q = q0.copy()
                q[3 * i:3 * i + 3] = (sgn * a_in, qh, qk)
                S.set_q(q)
                for p in ("thigh", "calf"):
                    gmin = min(gmin, S.gap("base", f"{leg}_{p}"))
            if gmin >= KHE_MIN:
                best, worst = a_in, gmin
            else:
                break
        out[leg] = (round(best, 2), worst)
        print(f"  {leg}: abad vào trong lớn nhất giữ khe >= {KHE_MIN} mm: {best:.2f} rad (khe nhỏ nhất {worst:.2f} mm)")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results" / "collision_v2_3.csv"))
    ap.add_argument("--limits", action="store_true")
    a = ap.parse_args()
    S = Scene()
    if a.limits:
        find_abad_in_limits(S)
        return
    rows = []
    q0 = stand_pose()

    S.set_q(q0)
    h = S.check(all_pairs())
    rows += [("A_stand", "", *x) for x in h]
    print(f"A. Tư thế đứng: {len(h)} vi phạm")

    nB, hitB, gminB = 0, 0, {}
    for i, leg in enumerate(LEGS):
        lim = [joint_limits(k, leg) for k in ("abad", "hip", "knee")]
        grid = [np.linspace(*lim[0], 5), np.linspace(*lim[1], 9), np.linspace(*lim[2], 5)]
        for qa, qh, qk in itertools.product(*grid):
            q = q0.copy()
            q[3 * i:3 * i + 3] = (qa, qh, qk)
            S.set_q(q)
            h = S.check(leg_pairs(leg))
            for p in ("thigh", "calf"):
                gminB[leg] = min(gminB.get(leg, 1e9), S.gap("base", f"{leg}_{p}"))
            nB += 1
            hitB += bool(h)
            rows += [("B_leg", f"{leg} abad={qa:.3f} hip={qh:.3f} knee={qk:.3f}", *x) for x in h]
    print(f"B. Lưới từng chân: {nB} tư thế, {hitB} tư thế vi phạm; khe nhỏ nhất thân-chân: "
          + ", ".join(f"{k} {v:.1f} mm" for k, v in gminB.items()))

    nC, hitC = 0, 0
    for side in ("L", "R"):
        f, r = LEGS.index("F" + side), LEGS.index("R" + side)
        hf, hr, kn = joint_limits("hip", "F" + side), joint_limits("hip", "R" + side), joint_limits("knee", "FL")
        for qhf, qhr, qkf, qkr in itertools.product(np.linspace(0.5 * sum(hf), hf[1], 4), np.linspace(hr[0], 0.5 * sum(hr), 4),
                                                    np.linspace(*kn, 3), np.linspace(*kn, 3)):
            q = q0.copy()
            q[3 * f + 1:3 * f + 3] = (qhf, qkf)
            q[3 * r + 1:3 * r + 3] = (qhr, qkr)
            S.set_q(q)
            h = S.check([(f"F{side}_{p}", f"R{side}_{s}") for p in PARTS for s in PARTS])
            nC += 1
            hitC += bool(h)
            rows += [("C_front_rear", f"{side} hipF={qhf:.2f} kneeF={qkf:.2f} hipR={qhr:.2f} kneeR={qkr:.2f}", *x) for x in h]
    print(f"C. Chân trước - chân sau: {nC} tư thế, {hitC} tư thế có khe < {KHE_MIN} mm hoặc chạm")

    g = TrotGait()
    nD, hitD = 0, 0
    for v in (0.10, 0.15):
        for ph in np.linspace(0, 1, 40, endpoint=False):
            q, ok = feet_to_joints(g.feet(ph, (v, 0.0, 0.0)))
            S.set_q(q)
            h = S.check(all_pairs())
            nD += 1
            hitD += bool(h)
            rows += [("D_trot", f"vx={v} phase={ph:.3f} ik_ok={ok}", *x) for x in h]
    print(f"D. Trot nền: {nD} mẫu, {hitD} mẫu vi phạm")

    rng = np.random.default_rng(0)
    nE, hitE = 0, 0
    for _ in range(400):
        ph = rng.uniform()
        cmd = (0.15, rng.uniform(-0.1, 0.1), rng.uniform(-0.5, 0.5))
        feet = g.feet(ph, cmd) + rng.uniform(-0.03, 0.03, size=(4, 3))
        q, ok = feet_to_joints(feet)
        S.set_q(q)
        h = S.check(all_pairs())
        nE += 1
        hitE += bool(h)
        rows += [("E_trot_residual", f"phase={ph:.3f} cmd=({cmd[0]:.2f},{cmd[1]:.2f},{cmd[2]:.2f}) ik_ok={ok}", *x) for x in h]
    print(f"E. Trot + lệnh ngang/xoay + nhiễu ±30 mm: {nE} mẫu, {hitE} mẫu vi phạm")

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["sweep", "pose", "link_a", "link_b", "kind", "value"])
        for r in rows:
            w.writerow([*r[:5], f"{r[5]:.2f}"])
    print(f"Đã ghi {a.out} ({len(rows)} dòng)")
    for r in [r for r in rows if not r[0].startswith("C_")][:40]:
        print("  ", r[0], r[1], r[2], "x", r[3], r[4], f"{r[5]:.2f}")


if __name__ == "__main__":
    main()
