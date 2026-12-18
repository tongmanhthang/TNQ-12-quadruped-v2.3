"""Thông số robot TNQ-12 - NGUỒN DỮ LIỆU DUY NHẤT (single source of truth).

Mọi thứ (URDF, MJCF, IK, dáng đi, mô hình Fusion) đều đọc kích thước từ file này.
Đổi kích thước ở đây -> chạy lại `python scripts/gen_model.py` là mô hình mô phỏng cập nhật theo.

Quy ước trục (REP-103, giống Unitree / ROS):
  x: tiến về phía trước, y: sang trái, z: hướng lên.
Thứ tự chân: FL (trước-trái), FR (trước-phải), RL (sau-trái), RR (sau-phải).
Mỗi chân 3 khớp: abad (xoay quanh x, dạng/khép chân), hip (quanh y), knee (quanh y).
Quy ước góc giống Unitree: hip dương -> chân vung ra sau; knee âm -> gối gập về phía sau.

Đơn vị SI: mét, kg, radian, N.m.
Ghi chú độ tin cậy:
  [thiết kế]  = giá trị mình chọn khi thiết kế, có thể đổi.
  [ước tính]  = chưa đo, phải cân/đo lại khi có phần cứng thật.
  [nhà bán]   = lấy theo mô tả shop, CHƯA kiểm chứng.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

KG_CM = 9.80665e-2  # 1 kg.cm = 0.0980665 N.m


@dataclass(frozen=True)
class ServoSpec:
    name: str = "Servo 25kg loai DS3225 (shop Tuyet Nga) - thong so khop DS3225"
    stall_torque_kgcm: float = 24.3      # [ước tính] nội suy tuyến tính theo áp giữa 21 kg.cm @5 V và 25 kg.cm @6.8 V (nhà bán) -> 6.5 V; CHƯA ĐO
    speed_s_per_60deg: float = 0.136     # [ước tính] 0.13 s/60° @6.8 V (nhà bán) x 6.8/6.5 (tốc độ không tải ~ tỉ lệ điện áp)
    voltage: float = 6.5                 # [thiết kế, D-003] áp buck cấp servo
    derate: float = 0.75                 # [thiết kế] chỉ dùng 75% mô-men kẹt trong mô phỏng (an toàn, nhiệt)
    mass: float = 0.060                  # [datasheet DS3225: 60-67 g; CAD dùng 60 g] cân lại khi có hàng
    size: tuple = (0.040, 0.020, 0.0405)  # [datasheet DS3225] dài x rộng x cao (gồm trục)

    @property
    def stall_torque(self) -> float:      # N.m
        return self.stall_torque_kgcm * KG_CM

    @property
    def torque_limit(self) -> float:      # N.m dùng trong mô phỏng
        return self.stall_torque * self.derate

    @property
    def max_speed(self) -> float:         # rad/s (không tải)
        return np.radians(60.0) / self.speed_s_per_60deg


@dataclass(frozen=True)
class RobotConfig:
    name: str = "tnq12"
    # ---------------- thân ----------------
    body_size: tuple = (0.176, 0.114, 0.096)   # [CAD v2.3, D-057] hộp thân 176x114, cao -50..+46 mm (gồm nắp); trước D-057: 0.088
    body_mass: float = 1.3266                   # [CAD v2.3, D-057] 1.2066 kg từ Fusion (thân sâu thêm 8 mm, khoang pin 170x54x30.5, lưới lỗ M3 trên nắp) + dây/vít 0.12 kg; trước D-057: 1.3135; v2.2: 1.3142
    wiring_fastener_mass: float = 0.12         # [ước tính] dây servo nối dài, dây nguồn 16 AWG, vít/đai ốc M3 — cân lại
    stance_x_shift: float = -0.0129            # [MJCF v2.3, D-049] trọng tâm toàn robot lệch -12.9 mm so với gốc thân (v2.2: -14.9 mm; servo gối dời lên gần hông nên trọng tâm chân tiến về trước) -> dời bàn chân đứng theo; đo lại khi lắp (cân 2 cân)
    hip_x: float = 0.115                       # [thiết kế] khớp abad cách tâm thân theo x
    hip_y: float = 0.043                       # [chốt v1] W = 86 mm (servo abad 20 mm nằm gọn trong thân 118 mm)
    # ---------------- chân ----------------
    abad_offset: float = 0.072                 # [CAD v1] tăng từ 60 lên 72 mm để đùi (chứa servo gối) không quét vào thân
    femur: float = 0.120                       # [thiết kế] đùi: khớp hip -> khớp knee
    tibia: float = 0.130                       # [thiết kế] cẳng: khớp knee -> tâm bàn chân
    foot_radius: float = 0.015                 # [CAD v2.3, D-046/D-054] mô phỏng: cầu R15 tại tâm bàn chân. Bàn chân thật (D-054) có đế lăn R25 chạm đất đúng điểm của cầu R15 ở tư thế đứng; lệch ≤ 0.5 mm chiều cao khi cẳng nghiêng ±0.3 rad (v2.2: R12)
    foot_contact_radius: float = 0.025         # [CAD v2.3, D-059, 16/12] VA CHẠM bàn chân = mặt đế lăn cầu R25 của ủng TPU (D-054)
    foot_contact_offset: float = 0.010         # [CAD v2.3, D-059] tâm cầu R25 lệch 10 mm LÊN trên (theo pháp tuyến đất ở tư thế đứng) so với tâm
                                               #   cầu R15 cũ -> điểm chạm đất lúc đứng trùng điểm cũ; foot_radius (cầu tương đương R15) giữ nguyên
                                               #   cho IK, chiều cao đứng, base_z, phần thưởng (h0) — không đổi tham số nào trong số đó
    shoulder_mass: float = 0.1354              # [CAD v2.2 = v2.3, không đổi] servo hông + horn abad + giá vai (có bệ ổ bi) + 2 ổ bi
    femur_mass: float = 0.1969                 # [CAD v2.3, D-044] servo gối (dời lên z -58) + horn hông + 2 nửa đùi cong + horn đĩa + tay quay + thanh đẩy + chốt + ổ 635ZZ/625ZZ gối + ống đệm (D-044, D-052); v2.2: 0.1792
    tibia_mass: float = 0.0512                 # [CAD v2.3, D-054] cẳng cong 12 mm + trục gối ISO 7379 Ø5 + ống đệm + chốt vai xuyên Ø4 + bàn chân TPU dạng ủng 11.0 g + bu lông M3x18 + đai ốc nylock; trước D-054: 0.0484; v2.2: 0.0366
    # ---------------- tư thế đứng ----------------
    stand_height: float = 0.205                # [thiết kế] tâm bàn chân thấp hơn khớp hip 0.205 m
    # ---------------- vật liệu / tiếp xúc ----------------
    foot_friction: float = 0.9                 # [ước tính] cao su trên sàn gạch/gỗ
    servo: ServoSpec = field(default_factory=ServoSpec)

    # -------------------------------------------------------------
    @property
    def leg_names(self):
        return ("FL", "FR", "RL", "RR")

    def hip_pos(self, leg: str) -> np.ndarray:
        sx = 1.0 if leg[0] == "F" else -1.0
        sy = 1.0 if leg[1] == "L" else -1.0
        return np.array([sx * self.hip_x, sy * self.hip_y, 0.0])

    @staticmethod
    def side(leg: str) -> float:
        return 1.0 if leg[1] == "L" else -1.0

    @property
    def total_mass(self) -> float:
        return self.body_mass + 4 * (self.shoulder_mass + self.femur_mass + self.tibia_mass)


CFG = RobotConfig()

# Giới hạn khớp (rad) - dùng chung cho URDF/MJCF/IK/env. Nguồn duy nhất.
# Đo bằng kiểm tra va chạm thể tích trong Fusion (CAD v2.1, 05/12/2026), chi tiết: 02_DESIGN/CAD_AUDIT_v2_1.md §4 ở nhánh Git luu_tru_ban_cu
# Kiểm lại trên CAD v2.2 (11/12/2026) bằng scripts/check_collisions.py (mesh CAD + chuỗi động học MuJoCo, KHE HỞ >= 1.5 mm cho cặp
# link không kề nhau, 900 tư thế lưới + trot + nhiễu), xem 02_DESIGN/CAD_AUDIT_v2_2.md §4
#   - abad vào trong (chân quặp vào thân): đùi chạm mép dưới thân ở 0.14 rad (đã vát mép thân 8 mm) -> 0.12
#   - abad ra ngoài 0.6 + hip lớn: đùi chạm thân/giá ổ -> 0.40 (an toàn tới hip 1.2 chân trước, 1.7 chân sau)
#   - hip chân TRƯỚC: -1.20..1.20 (đùi chạm thân khi vung ra sau xa hơn)
#   - hip chân SAU: 0.00..1.60 (vung ra trước < 0 -> bàn chân sau chạm cẳng chân trước; > 1.6 cùng abad ra 0.4 -> sát thân)
#   - knee: -2.60..-0.35 không chạm
#   - dải khớp mà dáng đi trot + residual ±30 mm thực sự dùng (đo trong MuJoCo): hip 0.19..1.10, knee -1.76..-0.79
#   Các TỔ HỢP góc gần biên vẫn có thể chạm (chân-chân, chân-thân): MJCF bật va chạm giữa các link + phạt trong reward.
# Quy ước URDF: abad dương = bàn chân đi về phía +y (ra ngoài với chân trái, vào trong với chân phải).
ABAD_OUT = 0.40
ABAD_IN = 0.12          # chân SAU
ABAD_IN_FRONT = 0.06    # chân TRƯỚC [CAD v2.2, D-031/D-036]: chạm thân ở 0.10 rad (đùi vung sau hết + gối gập); 0.06 giữ khe >= 1.5 mm (= 2 x độ rơ servo 1° x tay đòn 41 mm), dư 0.04 rad
HIP_FRONT = (-1.20, 1.20)
HIP_REAR = (0.00, 1.60)  # [CAD v2.2, D-036] 1.70 + abad ra ngoài 0.40 -> đùi sau cách thân 0.36 mm; 1.60 -> 1.74 mm
KNEE = (-2.20, -0.35)   # [CAD v2.3, D-052] -2.60 -> -2.20 (khe horn-thanh >= 1 mm): horn đĩa Ø25 của servo gối chạm thanh đẩy khi gập gối > 2.27 rad (trot chỉ dùng -1.76..-0.79)
JOINT_LIMITS = {   # bao ngoài của 4 chân (chỉ để tham khảo); giới hạn thật của từng chân: joint_limits()
    "abad": (-ABAD_OUT, ABAD_OUT),
    "hip": (min(HIP_FRONT[0], HIP_REAR[0]), max(HIP_FRONT[1], HIP_REAR[1])),
    "knee": KNEE,
}


def joint_limits(kind: str, leg: str) -> tuple:
    """Giới hạn khớp thật của 1 chân (leg = 'FL','FR','RL','RR')."""
    if kind == "abad":
        a_in = ABAD_IN_FRONT if leg[0] == "F" else ABAD_IN
        return (-a_in, ABAD_OUT) if leg[1] == "L" else (-ABAD_OUT, a_in)
    if kind == "hip":
        return HIP_FRONT if leg[0] == "F" else HIP_REAR
    return KNEE
