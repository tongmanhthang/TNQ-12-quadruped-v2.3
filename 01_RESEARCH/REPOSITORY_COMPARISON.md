# So sánh repository tham khảo — TNQ-12

Ngày nghiên cứu: 05/12/2026. Phương pháp: **clone toàn bộ mã nguồn** (`git clone`) và đọc file cấu hình, mã IK/gait, URDF, tài liệu lắp ráp, BOM; số commit và ngày commit cuối lấy từ `git log`.
Ký hiệu độ tin cậy: **[mã]** đọc trực tiếp trong source; **[doc]** đọc trong tài liệu của repo; **[nhận định]** đánh giá của nhóm.

## 1. Tóm tắt nhanh — phần CỨNG và phần MỀM của từng repo (không được lẫn)

| Repo | Phần cứng (cơ khí + điện) thuộc về | Phần mềm chạy trên đó |
|---|---|---|
| **KDY0523 Spot Micro** (Thingiverse, gốc của mọi bản dưới) | khung in 3D gốc, servo CLS6336HV hoặc MG996R | không có phần mềm |
| **mike4192/spotMicro** | khung KDY gốc + vai gia cố riêng; Raspberry Pi 3B, PCA9685, 12× PDI-HV5523MG, RPLidar A1 | ROS Kinetic (C++/Python) |
| **MZandtheRaspberryPi/spot_micro_demo** | khung KDY (bản remodel), Raspberry Pi 4, PCA9685, servo cao áp | **dùng lại phần mềm mike4192** — repo chỉ là nhật ký build |
| **michaelkubina/SpotMicroESP32** | khung **thiết kế lại** (in không cần support), ESP32-DevKitC + ESP32-CAM, PCA9685, relay, ACS712, XL4016/SZBK07 | **không có firmware** (chỉ code test) → trỏ sang Leika/Maarten Weyn |
| **runeharlyk/SpotMicroESP32-Leika** | **dùng cơ khí của Kubina/KDY** (tài liệu lắp ráp của Leika trỏ thẳng sang Kubina) + ESP32-S3 + PCA9685 + IMU | firmware ESP-IDF/FreeRTOS, web app, MuJoCo + PPO |

→ Kết luận quan trọng: **kích thước động học "Standard" trong firmware Leika chính là kích thước khung Kubina** (Leika `KIN_CONFIG_SPOTMICRO_ESP32 = {0.0605, 0.010, 0.1112, 0.1185, 0.2075, 0.078}` [mã] trùng với Kubina `kinematics/README.md`: L1 10, L2 60.5, L3 111.1, L4 118.5, thân 207.5×78 mm [doc]). Còn mike4192 dùng khung KDY gốc có số đo khác (hip 55, đùi 107.5, cẳng 130, thân 186×78 mm [mã: `spot_micro_motion_cmd.yaml`]).

## 2. Bảng so sánh chi tiết

| Tiêu chí | mike4192/spotMicro | spot_micro_demo | Kubina SpotMicroESP32 | Leika |
|---|---|---|---|---|
| **Mục đích** | robot Spot Micro chạy ROS, đi bộ + SLAM | ghi lại quá trình build bản mike4192 | phần cứng Spot Micro cho ESP32 | nền tảng hoàn chỉnh: firmware + app + mô phỏng/RL |
| **Tình trạng** [git] | 118 commit, cuối 20/03/2021 | 120 commit, cuối 29/05/2021 | 111 commit, cuối 25/11/2024 | 1626 commit, cuối 22/11/2026, rất sôi động (760 commit trong 2026) |
| **Cơ khí** | KDY gốc + vai gia cố (Thingiverse 4591999), STL trong `spot_micro_rviz/urdf/stl` (chỉ để hiển thị) | KDY remodel | 40+ chi tiết FreeCAD + STL: Chassis_Side, Inner/Outer/Top/Bottom Shoulder, Shoulder_Joint_Servomount + Servohorn_Cap + Ball_Bearing_Pin, Limb Top/Bottom Shell, Wrist, Foot_Tip (TPU), Covers [mã] | không có CAD thân; `hardware/printable` chỉ có giá đỡ (stand) [mã] |
| **Khối lượng nhựa** | — | — | tổng 884 g (364 g PLA đen + 496 g PLA trắng + 24 g TPU), file tính filament có sẵn [mã: xlsx] | — |
| **Ổ bi** | — | — | 625ZZ ở khớp vai và gối (bearing pin đối diện horn) [doc] | theo Kubina |
| **Điện tử** | RPi 3B, PCA9685, UBEC 5V/5A, LiPo 2S 4000 mAh, LCD 16×2 | RPi 4, PCA9685, LiPo 2S, servo cấp nguồn thẳng từ pin vì PCA9685 không chịu dòng | ESP32-DevKitC + ESP32-CAM, PCA9685 (I2C riêng, Fast-mode Plus 1 MHz), relay HW-482 ngắt servo, ACS712-30A, chia áp đo pin, XL4016 9A hoặc SZBK07 20A ~6.5 V, LM2596 5 V, MPU-6050, 2× HC-SR04, WS2812, OLED; file Fritzing + bảng pinout [mã] | ESP32/ESP32-S3/P4, PCA9685 0x40, IMU ICM-20948/BNO055/MPU6050 tự nhận, INA219, BMP180, HC-SR04, WS2812 [doc] |
| **Servo** | 12× PDI-HV5523MG (cao áp) | servo cao áp mô-men lớn | MG996R hoặc DS3218MG | Standard: MG996R tối thiểu, khuyên CLS6336HV, 20–35 kg [doc]; Pico: MG92B |
| **Điều khiển servo** | node `i2cpwm_board`, PWM 50 Hz; mỗi servo có `center`, `range`, `direction`, `center_angle_deg`; hiệu chuẩn bằng bảng tính + app bàn phím [mã + doc] | như mike4192 | hướng dẫn hiệu chuẩn min/max PWM, hệ số PWM/độ [doc] | `JointModel`: direction, center_angle, 2.0 count/độ; mỗi robot chỉ lưu kênh + PWM tâm; kẹp PWM 125–600; hiệu chuẩn trên web app có hình "expected pose" [mã: `joint_model.h`] |
| **IK** | thư viện con `spot_micro_kinematics_cpp` (theo bài báo IK quadruped của Sen et al.) [mã: .gitmodules] | Python IK theo notebook Florian Wilk | chưa làm ("still a lot to do") | `legIK` giải tích 3 khớp + IK thân 6 bậc (roll/pitch/yaw/xyz) [mã: `kinematics.h`] |
| **Gait** | walk 8 pha (mỗi lúc 1 chân nhấc, dịch trọng tâm) + trot; `swing_time 0.36 s`, `z_clearance 0.05 m`, `dt 0.02 s` [mã: yaml] | như mike4192 | — | trot Bézier + crawl 8 pha [doc] |
| **URDF** | xacro + STL KDY, RViz [mã] | dùng của mike4192 | không | `app/static/spot_micro.urdf.xacro` + stl.zip; MJCF cho Pico/standard/Yertle [mã] |
| **Mô phỏng** | RViz (chỉ hình, không vật lý) | — | — | MuJoCo + Gymnasium; Robot API chung cho sim và robot thật [doc] |
| **RL** | không | không | không | PPO residual (SB3) trên **Pico** (MG92B), domain randomization, xuất chính sách ra header C cho ESP32 [mã] |
| **License** [file LICENSE] | MIT | không có file LICENSE (mặc định: không cấp quyền dùng lại) | **GPL-3.0** — nếu sao chép/sửa file CAD của Kubina thì sản phẩm phái sinh phải giữ GPL-3.0; TNQ-12 chỉ kế thừa ý tưởng, tự vẽ lại | MIT |
| **Khả năng mở rộng** | thấp (ROS1 Kinetic đã EOL) | thấp | trung bình (chỉ phần cứng) | cao |
| **Ưu điểm** | tài liệu hiệu chuẩn servo rõ ràng; walk 8 pha ổn định; hệ trục TF2 chuẩn ROS | bài học thực tế về nguồn/servo | chi tiết in không support, BOM in 3D có khối lượng, sơ đồ nguồn có relay + đo dòng | firmware hiện đại, web app, mô phỏng + RL, sim-to-real có công cụ |
| **Nhược điểm** | Ubuntu 16.04 + ROS Kinetic, Pi 3B | không có mã riêng | không firmware; MG996R yếu | RL chỉ cho Pico nhỏ; hệ trục firmware (x trước, y lên, z ngang) khác ROS; không có CAD thân |
| **Nên kế thừa** | quy trình hiệu chuẩn servo, ý tưởng walk 8 pha cho chế độ đi chậm an toàn, cấu hình tham số dạng YAML | danh sách lỗi cần tránh | kiến trúc cơ khí (vai có ổ bi đỡ phía đối diện horn, đùi chứa servo gối), sơ đồ nguồn (relay + đo dòng + buck 20 A), file filament | firmware, JointModel, IK, gait, web app, cách huấn luyện residual PPO |
| **Không nên dùng** | ROS Kinetic, Raspberry Pi làm não chính | cấp servo thẳng từ pin 2S (8.4 V vượt 6.8 V của DS3225), bỏ BMS | ESP32-CAM làm MCU phụ (thay bằng ESP32-S3 có camera) | mô hình Pico và hằng số MG92B khi mô phỏng robot servo 25 kg |

## 3. Các dự án tương tự (đã clone/đọc)

| Dự án | Điểm chính | Phù hợp với TNQ-12? |
|---|---|---|
| **StanfordQuadruped (Pupper v1)** | Python, gait scheduler + stance/swing controller + IK, servo hobby; `LEG_L1 0.1235, LEG_L2 0.115, ABDUCTION_OFFSET 0.03` [mã: `pupper/Config.py`]; repo đã **end-of-life** (Pupper v3 dùng động cơ brushless) [doc] | **Kiến trúc điều khiển** (gait scheduler tách stance/swing) rất đáng học; phần cứng không dùng |
| **OpenQuadruped/spot_mini_mini** | PyBullet + Gym; RL bằng **ARS** (có thêm thư viện SAC/TD3), gait Bézier 12 điểm, D² gait modulation; phần cứng thiết kế lại "OpenQuadruped": dồn servo lên hông, cẳng chân truyền bằng **đai**, Teensy 4.0 + RPi; dừng phát triển 11/2020 [mã + doc] | Ý tưởng residual-gait + Bézier (Leika cũng kế thừa); ý tưởng **dời servo gối lên hông** để giảm quán tính chân — để dành cho bản v2 |
| **SpotMicroAI** | cộng đồng Spot Micro, mô phỏng PyBullet với gait Bézier và tham số thân/địa hình ngẫu nhiên; khuyên CLS6336HV, MG996R là phương án thay thế; repo trên GitLab (bị chặn khi clone, chỉ đọc được tài liệu web) | Tham khảo tài liệu lắp ráp; không dùng mã |

## 4. Kiến trúc thống nhất cho TNQ-12 → xem `ARCHITECTURE.md`

## 5. Phiên bản đã nghiên cứu (để tái lập)

| Repo | Commit | Ngày commit cuối | Giấy phép |
|---|---|---|---|
| runeharlyk/SpotMicroESP32-Leika | `818f154682f705a0b93f8c0547533af7ca42b9b3` | 22/11/2026 | MIT |
| michaelkubina/SpotMicroESP32 | `2f10e14464ece1bc9854d45a718071c9b35c8ede` | 25/11/2024 | GPL-3.0 |
| mike4192/spotMicro | `2a34f5d303dff91b62180031b31ef512a672f3c3` | 20/03/2021 | MIT |
| MZandtheRaspberryPi/spot_micro_demo | `3104f8ea91195c6368a63fee490e3dee89bd26e3` | 29/05/2021 | không có file LICENSE |
| stanfordroboticsclub/StanfordQuadruped | `dc0c5e2089cf2c0aac3c59982a4f140c31803175` | 03/07/2024 | MIT |
| OpenQuadruped/spot_mini_mini | `c7e4905be176c63fa0e68a09c177b937e916fa60` | 05/10/2022 | MIT |
| SpotMicroAI (GitLab) | không clone được (GitLab trả 403) — chỉ đọc tài liệu web | — | — |

Bản zip Leika trong thư mục của bạn (`SpotMicroESP32-Leika-master.zip`) có cùng cấu trúc với commit trên; phân tích mã chi tiết dùng bản clone.

## 6. CHỐT
Kiến trúc chốt: xem `ARCHITECTURE.md` và `DECISION_LOG.md` (D-001). Servo chốt: `02_DESIGN/SERVO_INTERFACE_SPEC.md` (D-003).
