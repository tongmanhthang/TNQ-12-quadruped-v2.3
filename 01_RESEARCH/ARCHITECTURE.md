# Kiến trúc thống nhất TNQ-12: Leika + mike4192 + Kubina SpotMicroESP32

Nguyên tắc: kế thừa **đúng phần của từng repo**, không trộn phần cứng của repo này với phần mềm của repo khác một cách vô căn cứ. Không chép nguyên file; mọi phần kế thừa ghi nguồn.

## Bảng phân công nguồn gốc

| Lớp | Kế thừa từ | Cụ thể | TNQ-12 làm gì |
|---|---|---|---|
| **Cơ khí – kiến trúc** | KDY0523 → **Kubina** (khung Leika "Standard" dùng) | vai có servo abad trong thân, giá vai ôm servo hông, **ổ bi 625ZZ đỡ phía đối diện horn**, đùi chứa servo gối truyền động trực tiếp, đệm chân TPU, in không support | **Tự vẽ lại trên Fusion** cho servo DS3225, to hơn ~8–10% (đùi 120, cẳng 130), thân rộng hơn để chứa điện tử. Không chép file CAD của Kubina (GPL-3.0) |
| **Cơ khí – gia cố** | **mike4192** | ý tưởng vai gia cố thêm tấm đỡ trục abad | áp dụng: tấm đỡ đối diện servo abad |
| **Điện tử – nguồn** | **Kubina** | relay ngắt riêng nguồn servo, đo dòng, buck 20 A, buck 5 V riêng | giữ; thay ACS712 bằng INA219 (Leika hỗ trợ sẵn) |
| **Điện tử – điều khiển** | **Leika** | ESP32-S3 + PCA9685 (0x40) + IMU (ICM-20948/BNO055/MPU6050), I2C SDA 47 / SCL 21 trên `esp32-s3-n8r2` | giữ nguyên để chạy firmware Leika |
| **Firmware** | **Leika** | FreeRTOS, `legIK`, trot Bézier + crawl, web app, hiệu chuẩn servo, OTA | thêm biến thể `KinConfig` + `JointModel` cho TNQ-12 |
| **Hiệu chuẩn servo** | **mike4192** (quy trình, bảng tính) + **Leika** (web app) | đặt servo ở tâm trước khi lắp horn, đo 2 vị trí chuẩn/khớp | viết checklist hiệu chuẩn cho TNQ-12 |
| **Dáng đi chậm an toàn** | **mike4192** | walk 8 pha, dịch thân trước khi nhấc chân | dùng khi thử phần cứng lần đầu (Leika có crawl 8 pha tương tự) |
| **Mô phỏng + RL** | **Leika** (ý tưởng) + Stanford Pupper (tách stance/swing) + spot_mini_mini (Bézier residual) | MuJoCo + Gymnasium + SB3 PPO residual | đã viết lại cho TNQ-12 (`robotdog/`), chạy trên **Ubuntu** |
| **Mô tả robot** | ROS/URDF chuẩn (REP-103) | URDF + mesh Fusion, MJCF | `models/` sinh từ `robotdog/config.py` |

## Sơ đồ khối

```
 Pin LiPo 2S ─ cầu chì 20A ─ công tắc ─┬─ INA219 ─ relay/MOSFET ─ Buck SZBK07 6.5V ─ PCA9685 V+ ─ 12 servo DS3225
                                        └─ Buck LM2596 5.0V ─ ESP32-S3 (5V) ─┬─ I2C (SDA47/SCL21) ─ PCA9685, IMU, INA219
                                                                              └─ (tuỳ chọn) camera, HC-SR04, WS2812
 Windows: Fusion → STEP/STL → URDF        Ubuntu: MuJoCo + PPO → chính sách → (sau) firmware Leika trên ESP32-S3
```
