"""Bộ tạo dáng đi trot (chéo) mở - không cần học, dùng làm "dáng đi nền" cho RL.

Ý tưởng (giống firmware Leika / spot_mini_mini):
  - Một đồng hồ pha phi ∈ [0,1) chạy với tần số `freq`.
  - Trot: cặp chéo FL+RR lệch pha 0, FR+RL lệch pha 0.5.
  - Trong pha chống (stance, chân chạm đất): bàn chân trượt về sau với vận tốc = -v_thân.
  - Trong pha vung (swing): bàn chân nhấc lên theo đường cong Bézier và đưa ra trước.
Đầu vào: lệnh vận tốc [vx (m/s), vy (m/s), yaw_rate (rad/s)] trong hệ thân.
Đầu ra: vị trí 4 bàn chân trong hệ thân (4,3) -> đưa vào IK.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import CFG
from .kinematics import default_feet

TROT_OFFSETS = np.array([0.0, 0.5, 0.5, 0.0])  # FL, FR, RL, RR


@dataclass
class GaitParams:
    freq: float = 1.5          # Hz - [quét trên CAD v2.1, 05/12] 1.5/2.0/2.5 Hz x duty 0.5/0.6 x nhấc 20/30 mm
    duty: float = 0.6          # tỉ lệ chân chạm đất (0.6 = trot có pha 4 chân chạm -> đỡ tải servo)
    step_height: float = 0.020  # m - nhấc 20 mm: mô-men TB lớn nhất 45% giới hạn, bám 104-108% vận tốc lệnh
    max_stride: float = 0.090  # m - giới hạn độ dài sải (an toàn cho IK)


def bezier(t, pts):
    """Đường cong Bézier bậc n, t ∈ [0,1], pts (n+1, k)."""
    n = len(pts) - 1
    from math import comb
    return sum(comb(n, i) * (1 - t) ** (n - i) * t ** i * pts[i] for i in range(n + 1))


# Điểm điều khiển Bézier của pha vung: (tỉ lệ theo sải, tỉ lệ theo độ cao).
# Hai điểm đầu/cuối có x vượt ±0.5 một chút để chân "rút về" rồi "vươn tới" mềm, vận tốc chạm đất nhỏ.
SWING_CTRL = np.array([[-0.5, 0.0], [-0.65, 0.5], [-0.6, 1.0], [0.0, 1.0],
                       [0.6, 1.0], [0.65, 0.5], [0.5, 0.0]])
SWING_PEAK = float(bezier(0.5, SWING_CTRL)[1])


class TrotGait:
    def __init__(self, params: GaitParams = GaitParams(), cfg=CFG):
        self.p, self.cfg = params, cfg
        self.home = default_feet(cfg)
        self.phase = 0.0

    def reset(self):
        self.phase = 0.0

    def step(self, dt: float, cmd) -> np.ndarray:
        self.phase = (self.phase + self.p.freq * dt) % 1.0
        return self.feet(self.phase, cmd)

    def feet(self, phase: float, cmd) -> np.ndarray:
        vx, vy, wz = cmd
        T = 1.0 / self.p.freq
        t_stance = self.p.duty * T
        feet = self.home.copy()
        moving = abs(vx) + abs(vy) + abs(wz) > 1e-4
        for i in range(4):
            # vận tốc bàn chân cần có do thân chạy thẳng + quay (v + w x r)
            r = self.home[i]
            v_foot = np.array([vx - wz * r[1], vy + wz * r[0]])
            stride = v_foot * t_stance                      # độ dời trong 1 pha chống
            n = np.linalg.norm(stride)
            if n > self.p.max_stride:
                stride *= self.p.max_stride / n
            if not moving:
                continue
            ph = (phase + TROT_OFFSETS[i]) % 1.0
            if ph < self.p.duty:                           # STANCE: trượt từ +stride/2 về -stride/2
                s = ph / self.p.duty
                xy = stride * (0.5 - s)
                dz = 0.0
            else:                                          # SWING: Bézier từ -stride/2 tới +stride/2
                s = (ph - self.p.duty) / (1 - self.p.duty)
                h = self.p.step_height
                b = bezier(s, SWING_CTRL)
                xy = stride * b[0]
                dz = h * b[1] / SWING_PEAK
            feet[i, 0] += xy[0]
            feet[i, 1] += xy[1]
            feet[i, 2] += dz
        return feet
