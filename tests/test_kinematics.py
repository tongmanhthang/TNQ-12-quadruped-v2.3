"""Kiểm tra tự động: chạy `python -m pytest -q`."""
import sys
from pathlib import Path

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from robotdog.config import CFG, joint_limits  # noqa: E402
from robotdog.kinematics import leg_fk, leg_ik, stand_pose  # noqa: E402


def test_ik_inverts_fk():
    rng = np.random.default_rng(0)
    for _ in range(500):
        leg = rng.choice(CFG.leg_names)
        side = CFG.side(leg)
        q = np.array([rng.uniform(*joint_limits(k, leg)) for k in ("abad", "hip", "knee")])
        zp = -CFG.femur * np.cos(q[1]) - CFG.tibia * np.cos(q[1] + q[2])
        if zp > -0.03:      # vùng làm việc: bàn chân ở dưới khớp hip
            continue
        p = leg_fk(q, side)
        q2, ok = leg_ik(p, side, CFG, leg)
        assert ok
        assert np.linalg.norm(leg_fk(q2, side) - p) < 1e-9


def test_fk_matches_mujoco():
    m = mujoco.MjModel.from_xml_path(str(ROOT / "models" / "scene.xml"))
    d = mujoco.MjData(m)
    q = np.tile([0.2, 0.6, -1.3], 4)
    d.qpos[:7] = [0, 0, 0.5, 1, 0, 0, 0]
    d.qpos[7:] = q
    mujoco.mj_kinematics(m, d)
    for i, leg in enumerate(CFG.leg_names):
        p = d.site_xpos[m.site(f"{leg}_foot_site").id] - [0, 0, 0.5]
        assert np.allclose(p, CFG.hip_pos(leg) + leg_fk(q[3 * i:3 * i + 3], CFG.side(leg)), atol=1e-9)


def test_stands_still():
    m = mujoco.MjModel.from_xml_path(str(ROOT / "models" / "scene.xml"))
    d = mujoco.MjData(m)
    mujoco.mj_resetDataKeyframe(m, d, 0)
    d.ctrl[:] = stand_pose()
    for _ in range(1500):
        mujoco.mj_step(m, d)
    assert abs(d.qpos[2] - (CFG.stand_height + CFG.foot_radius)) < 0.02


def test_ik_out_of_workspace_is_safe():
    """Điểm ngoài vùng làm việc / vượt giới hạn: ok=False và góc trả về vẫn trong giới hạn khớp."""
    from robotdog.kinematics import leg_ik_info
    d = CFG.abad_offset
    for leg in CFG.leg_names:
        s = CFG.side(leg)
        lim = np.array([joint_limits(k, leg) for k in ("abad", "hip", "knee")])
        xh = -0.24 if leg[0] == "F" else 0.24   # vượt hip: chân trước vung quá xa về sau, chân sau vung ra trước
        for p in ([0, s * d, -0.30], [0, s * 0.03, 0.0], [0, s * d, -0.005], [xh, s * d, -0.05], [0, 0, -0.205]):
            q, ok = leg_ik(np.array(p, float), s, CFG, leg)
            assert not ok
            assert np.all(q >= lim[:, 0] - 1e-9) and np.all(q <= lim[:, 1] + 1e-9)
            info = leg_ik_info(np.array(p, float), s, CFG, leg)
            assert info["reason"] != ""


def test_fk_matches_fusion_cad():
    """FK Python so với tâm bàn chân đo trong Fusion (CAD v2.2) ở 24 tư thế: sai số < 0.5 mm."""
    import json
    data = json.loads((ROOT / "cad" / "v2_2" / "fusion_fk_measurements.json").read_text())
    for leg, poses in data.items():
        for r in poses:
            p_cad = (np.array(r["world_mm"]["foot"]) - [0, 0, 217.0]) / 1000.0
            p_py = CFG.hip_pos(leg) + leg_fk(np.array(r["q_urdf"]), CFG.side(leg))
            assert np.linalg.norm(p_cad - p_py) < 0.5e-3
