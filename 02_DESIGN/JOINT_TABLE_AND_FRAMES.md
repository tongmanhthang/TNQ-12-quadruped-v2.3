# Hệ toạ độ và bảng khớp (CAD = URDF = MJCF = IK)

> Ghi chú (12/12/2026): thư mục `ban_cu/` (bản cũ v0–v2.1, kết quả pilot, tài liệu lưu) đã bỏ khỏi nhánh `main` và được giữ nguyên ở nhánh Git **`luu_tru_ban_cu`** — mọi đường dẫn `ban_cu/...` dưới đây xem ở nhánh đó (`git switch luu_tru_ban_cu` hoặc `git show luu_tru_ban_cu:<đường dẫn>`).

## Hệ toạ độ
- **World/Fusion**: sàn = mặt XY (Z = 0), Z lên, X hướng mũi robot, Y sang trái.
- **base_link (`base`)**: gốc tại tâm thân, trục trùng world khi đứng; tâm thân cao **217 mm** khi đứng.
- **Link chân**: gốc tại tâm khớp của chính nó (CAD component, STL, URDF dùng cùng gốc).
- Quy ước góc theo Unitree/REP-103: hip dương → chân vung ra sau; knee âm → gối gập về sau. **Fusion: góc = −góc URDF.**
- Firmware Leika dùng x trước, **y lên**, z ngang và thứ tự chân FR, FL, RR, RL → bảng chuyển đổi làm ở giai đoạn phần cứng.

## Bảng khớp (chân FL; FR lật dấu y, RL lật dấu x, RR lật cả hai)

| Joint | Cha → Con | Origin (m, trong khung cha) | Trục | Giới hạn (rad) | Effort (N·m) | Vận tốc (rad/s) | Servo |
|---|---|---|---|---|---|---|---|
| `FL_abad` | base → FL_shoulder | (0.115, 0.043, 0) | +X | **−0.12 … 0.40** (phải: −0.40 … 0.12) | 1.84 | 8.06 | abad, trong thân |
| `FL_hip` | FL_shoulder → FL_thigh | (0, 0.072, 0) | +Y | **trước −1.20 … 1.20; sau 0.00 … 1.70** | 1.84 | 8.06 | hông, trong giá vai |
| `FL_knee` | FL_thigh → FL_calf | (0, 0, −0.120) | +Y | −2.60 … −0.35 | 1.84 | 8.06 | gối, trong đùi |
| `FL_foot_fixed` | FL_calf → FL_foot | (0, 0, −0.130) | cố định | — | — | — | tâm đệm chân R12 |

Effort = 75% mô-men kẹt 2.45 N·m (giả định thiết kế); vận tốc = 60°/0.13 s.
**Giới hạn v2.1 đo bằng va chạm thể tích** (CAD_AUDIT_v2_1 §4, D-021): mỗi chân đi qua 27 góc của hộp giới hạn → 102/108 sạch; 6 tư thế góc (abad vào trong + hip trước tối đa) chạm thân → MuJoCo bật va chạm link–link + phạt. ~~Giới hạn v2 "25 tư thế 0 va chạm"~~ là sai (K12). Nguồn số: `robotdog/config.py` → `joint_limits()`.

## Tư thế tham chiếu (URDF, rad)
| Tư thế | abad | hip | knee | Ghi chú |
|---|---|---|---|---|
| Đứng (mô phỏng, v2.1) | 0 | 0.6964 | −1.2145 | bàn chân dời −12.6 mm theo trọng tâm (`stance_x_shift`), tâm thân 217 mm |
| Đứng (CAD hiển thị) | 0 | 0.6379 | −1.2199 | chân ngay dưới hông — tư thế xuất STEP/ảnh |
| Ngồi | trước (0, 0.25, −0.7) / sau (0, 1.3, −2.3) | | | đã kiểm va chạm |
| Duỗi | 0 | 0 | −0.35 | |
| Co nằm | 0 | 1.2 | −2.5 | |
| Nâng 1 chân | 0 | 0.2 | −1.9 | từng chân, 3 chân còn lại đứng |

## Khối lượng – trọng tâm – quán tính (từ CAD v2.1, `ban_cu/models/inertial_cad_v2_1.json`)
| Link | m (kg) | Trọng tâm (mm, khung link) | Ixx, Iyy, Izz (kg·mm²) |
|---|---|---|---|
| base (CAD) | 1.148 (+0.12 dây/vít trong URDF) | (3.3, 0.1, −3.5) | 1989, 8583, 8921 |
| FL_shoulder | 0.136 | (0.5, 0.0, −5.8) | 112, 55, 96 |
| FL_thigh | 0.181 | (0, −31.5, −75.2) | 447, 427, 44 |
| FL_calf | 0.035 | (0, −1.1, −53.8) | 97, 98, 2 |
