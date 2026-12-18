"""Giới hạn mô-men theo tốc độ của servo (đường đặc tính động cơ DC đơn giản) — dùng cho MuJoCo.

MJCF khai báo servo bằng actuator `position` có `forcerange` cố định (= derate x mô-men kẹt). Như vậy servo
"cho" đủ mô-men ở MỌI tốc độ — lạc quan. Servo thật (động cơ DC + hộp số) có đường đặc tính gần tuyến tính:

    tau_max(w) = tau_stall * (1 - |w| / w0)       khi tau cùng chiều w (động cơ kéo)

với w0 = tốc độ không tải. Khi tau ngược chiều w (servo đang hãm), giữ giới hạn derate x tau_stall.
Giới hạn dùng ở đây = min(derate x tau_stall, đường đặc tính) — [ước tính], phải thay bằng số đo trên bàn thử
(mô-men kẹt và tốc độ không tải ở 6.5 V).

Cách dùng: gọi `apply(model, data)` NGAY TRƯỚC mỗi `mujoco.mj_step`.
"""
from __future__ import annotations

import numpy as np

from .config import CFG


class ServoTorqueSpeed:
    def __init__(self, model, cfg=CFG, enabled: bool = True):
        self.enabled = enabled
        s = cfg.servo
        self.tau_s = s.stall_torque
        self.cap = s.torque_limit
        self.w0 = s.max_speed
        jid = model.actuator_trnid[:, 0]
        self.dof = model.jnt_dofadr[jid]
        self.nominal = model.actuator_forcerange.copy()

    def limits(self, qvel):
        w = qvel[self.dof]
        line = np.clip(self.tau_s * (1.0 - np.abs(w) / self.w0), 0.0, None)
        mot = np.minimum(self.cap, line)            # giới hạn khi kéo theo chiều w
        hi = np.where(w >= 0, mot, self.cap)
        lo = np.where(w >= 0, -self.cap, -mot)
        return lo, hi

    def apply(self, model, data):
        if not self.enabled:
            return
        lo, hi = self.limits(data.qvel)
        model.actuator_forcerange[:, 0] = lo
        model.actuator_forcerange[:, 1] = hi
