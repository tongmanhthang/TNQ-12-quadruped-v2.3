"""Động học thuận (FK) và nghịch (IK) giải tích cho chân 3 khớp abad-hip-knee.

Hệ toạ độ của chân: gốc tại khớp abad, trục trùng hệ thân (x trước, y trái, z lên).

FK (đi từ khớp ra bàn chân):
  1) Xoay q1 quanh x (abad)
  2) Tịnh tiến ngang s*d theo y (d = abad_offset, s = +1 chân trái, -1 chân phải)
  3) Xoay q2 quanh y (hip), đi xuống femur l1
  4) Xoay q3 quanh y (knee), đi xuống tibia l2
Trong mặt phẳng chân (sau khi xoay abad):
  x' = -l1 sin(q2) - l2 sin(q2+q3)
  z' = -l1 cos(q2) - l2 cos(q2+q3)

Cách IK tương tự `legIK` trong firmware Leika (esp32/include/kinematics.h), viết lại theo quy ước Unitree.
"""
from __future__ import annotations

import numpy as np

from .config import CFG, joint_limits


def leg_fk(q, side: float, cfg=CFG) -> np.ndarray:
    q1, q2, q3 = q
    l1, l2, d = cfg.femur, cfg.tibia, cfg.abad_offset
    xp = -l1 * np.sin(q2) - l2 * np.sin(q2 + q3)
    zp = -l1 * np.cos(q2) - l2 * np.cos(q2 + q3)
    yp = side * d
    c, s = np.cos(q1), np.sin(q1)
    return np.array([xp, c * yp - s * zp, s * yp + c * zp])


def leg_ik(p, side: float, cfg=CFG, leg: str | None = None):
    """Trả về (q, ok). ok=False nếu điểm ngoài tầm với hoặc vượt giới hạn khớp.
    leg: 'FL','FR','RL','RR' để dùng giới hạn khớp riêng của chân; None -> suy ra từ side, coi là chân trước.

    Khi không đạt được điểm đích, góc trả về luôn nằm trong giới hạn và được chọn theo thứ tự (chiếu tuần tự):
      1) abad kẹp vào giới hạn, rồi đưa điểm đích về mặt phẳng chân ứng với abad đã kẹp;
      2) knee kẹp vào giới hạn (khoảng cách hip-bàn chân bị kẹp), hip tính lại để bàn chân vẫn nằm trên
         đường thẳng hip -> điểm đích (giữ hướng);
      3) hip kẹp vào giới hạn.
    """
    x, y, z = p
    l1, l2, d = cfg.femur, cfg.tibia, cfg.abad_offset
    leg = leg or ("FL" if side > 0 else "FR")
    lims = np.array([joint_limits("abad", leg), joint_limits("hip", leg), joint_limits("knee", leg)])
    ok = True
    # (1) abad: góc của mặt phẳng chân
    r2 = y * y + z * z
    if r2 < d * d:
        ok, r2 = False, d * d
    zp = -np.sqrt(r2 - d * d)                 # bàn chân luôn ở dưới khớp
    q1 = np.arctan2(z, y) - np.arctan2(zp, side * d)
    q1 = (q1 + np.pi) % (2 * np.pi) - np.pi
    if q1 < lims[0, 0] - 1e-9 or q1 > lims[0, 1] + 1e-9:
        ok = False
        q1 = float(np.clip(q1, *lims[0]))
        c, s_ = np.cos(q1), np.sin(q1)
        zp = -s_ * y + c * z                  # toạ độ z' của điểm đích trong mặt phẳng chân đã kẹp
    # (2) knee: từ định lý cos
    D = (x * x + zp * zp - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    if abs(D) > 1.0:
        ok = False
        D = np.clip(D, -1.0, 1.0)
    q3 = -np.arccos(D)                          # gối gập về sau (knee âm)
    if q3 < lims[2, 0] - 1e-9 or q3 > lims[2, 1] + 1e-9:
        ok = False
        q3 = float(np.clip(q3, *lims[2]))
    # (3) hip: hướng hip -> điểm đích trừ góc lệch do gối gập
    q2 = np.arctan2(-x, -zp) - np.arctan2(l2 * np.sin(q3), l1 + l2 * np.cos(q3))
    if q2 < lims[1, 0] - 1e-9 or q2 > lims[1, 1] + 1e-9:
        ok = False
        q2 = float(np.clip(q2, *lims[1]))
    return np.array([q1, q2, q3]), ok


def leg_ik_info(p, side: float, cfg=CFG, leg: str | None = None) -> dict:
    """IK kèm chẩn đoán (dùng cho kiểm tra và báo cáo; huấn luyện dùng leg_ik).

    Trả về dict:
      q            : góc khớp đã kẹp vào giới hạn của chân (rad)
      q_raw        : nghiệm giải tích trước khi kẹp (rad); nếu điểm ngoài tầm với thì là nghiệm của điểm gần nhất trên biên
      reachable    : True nếu điểm nằm trong vùng hình học l1, l2, d với được (chưa xét giới hạn khớp)
      within_limits: True nếu q_raw nằm trong giới hạn khớp
      reason       : '' | 'inside_abad_cylinder' | 'too_far' | 'too_close' | 'joint_limit:<khớp>'
      p_reached    : FK(q) - vị trí bàn chân thật sự đạt được sau khi kẹp
      error        : |p_reached - p| (m)
    """
    x, y, z = p
    l1, l2, d = cfg.femur, cfg.tibia, cfg.abad_offset
    reason = []
    r2 = y * y + z * z
    if r2 < d * d:
        reason.append("inside_abad_cylinder")
    L2 = x * x + max(r2 - d * d, 0.0)
    if np.sqrt(L2) > l1 + l2:
        reason.append("too_far")
    elif np.sqrt(L2) < abs(l1 - l2):
        reason.append("too_close")
    q, _ = leg_ik(p, side, cfg, leg)
    # nghiệm trước khi kẹp
    leg_ = leg or ("FL" if side > 0 else "FR")
    lims = np.array([joint_limits("abad", leg_), joint_limits("hip", leg_), joint_limits("knee", leg_)])
    q_raw = _ik_raw(p, side, cfg)
    names = ("abad", "hip", "knee")
    bad = [names[i] for i in range(3) if q_raw[i] < lims[i, 0] - 1e-6 or q_raw[i] > lims[i, 1] + 1e-6]
    reason += [f"joint_limit:{b}" for b in bad]
    pr = leg_fk(q, side, cfg)
    return dict(q=q, q_raw=q_raw, reachable=not any(r in reason for r in ("inside_abad_cylinder", "too_far", "too_close")),
                within_limits=not bad, reason=",".join(reason), p_reached=pr, error=float(np.linalg.norm(pr - np.asarray(p))))


def _ik_raw(p, side, cfg=CFG):
    """Nghiệm giải tích không kẹp giới hạn khớp (biên tầm với vẫn được chiếu như leg_ik)."""
    x, y, z = p
    l1, l2, d = cfg.femur, cfg.tibia, cfg.abad_offset
    r2 = max(y * y + z * z, d * d)
    zp = -np.sqrt(r2 - d * d)
    q1 = np.arctan2(z, y) - np.arctan2(zp, side * d)
    q1 = (q1 + np.pi) % (2 * np.pi) - np.pi
    D = np.clip((x * x + zp * zp - l1 * l1 - l2 * l2) / (2 * l1 * l2), -1.0, 1.0)
    q3 = -np.arccos(D)
    q2 = np.arctan2(-x, -zp) - np.arctan2(l2 * np.sin(q3), l1 + l2 * np.cos(q3))
    return np.array([q1, q2, q3])


def feet_to_joints(feet_body: np.ndarray, cfg=CFG):
    """feet_body: (4,3) vị trí bàn chân trong hệ thân. Trả về 12 góc khớp theo thứ tự FL,FR,RL,RR x (abad,hip,knee)."""
    q = np.zeros(12)
    all_ok = True
    for i, leg in enumerate(cfg.leg_names):
        p = feet_body[i] - cfg.hip_pos(leg)
        qi, ok = leg_ik(p, cfg.side(leg), cfg, leg)
        q[3 * i:3 * i + 3] = qi
        all_ok &= ok
    return q, all_ok


def default_feet(cfg=CFG, height=None) -> np.ndarray:
    """Vị trí bàn chân khi đứng: dưới khớp hip, lệch ngang abad_offset, dời dọc stance_x_shift để đa giác chống đỡ ôm trọng tâm."""
    h = cfg.stand_height if height is None else height
    feet = np.zeros((4, 3))
    for i, leg in enumerate(cfg.leg_names):
        feet[i] = cfg.hip_pos(leg) + np.array([cfg.stance_x_shift, cfg.side(leg) * cfg.abad_offset, -h])
    return feet


def stand_pose(cfg=CFG) -> np.ndarray:
    q, ok = feet_to_joints(default_feet(cfg), cfg)
    assert ok, "Tư thế đứng nằm ngoài tầm với - kiểm tra stand_height"
    return q


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    print("Góc khớp khi đứng (rad):", stand_pose().reshape(4, 3))
    rng = np.random.default_rng(0)
    worst = 0.0
    for _ in range(2000):
        side = rng.choice([-1.0, 1.0])
        q = np.array([rng.uniform(-0.5, 0.5), rng.uniform(-0.8, 1.8), rng.uniform(-2.4, -0.5)])
        p = leg_fk(q, side)
        q2, ok = leg_ik(p, side)
        if ok:
            worst = max(worst, np.linalg.norm(leg_fk(q2, side) - p))
    print(f"Sai số FK(IK(p)) lớn nhất: {worst*1000:.6f} mm")
