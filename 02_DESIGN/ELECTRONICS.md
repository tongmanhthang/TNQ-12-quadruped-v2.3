# Thiết kế điện tử TNQ-12 (định hướng phần cứng — CHƯA mua, CHƯA kiểm chứng phần cứng)

## 1. Kiểm tra lựa chọn linh kiện (không chọn chỉ vì repo dùng)
| Linh kiện | Kiểm tra | Kết luận |
|---|---|---|
| **ESP32-S3** (DevKitC N8R8/N16R8) | 2 nhân 240 MHz, FPU; I2C 2 kênh tới 1 MHz; Wi-Fi để điều khiển/telemetry; firmware Leika hỗ trợ sẵn (env `esp32-s3-n8r2`, SDA 47/SCL 21) | ✅ đủ cho IK + gait 50–100 Hz + MLP nhỏ (Leika xuất chính sách PPO sang header C) |
| **PCA9685** | 16 kênh PWM 12 bit, 24–1526 Hz; ghi 12 kênh qua I2C 400 kHz ≈ 1.3 ms (52 byte) → trễ ≪ chu kỳ servo 20 ms. **Đường V+ trên board mảnh — KHÔNG cho dòng servo đi qua** | ✅ chỉ dùng làm nguồn tín hiệu; nguồn servo đi qua thanh phân phối riêng |
| **Servo DS3225** | 4.8–6.8 V, kẹt 2.1–2.9 A/servo | ⚠️ bắt buộc hạ áp; không cấp thẳng 2S (8.4 V) |
| **Buck SZBK07 20 A** | 6.5 V; dòng liên tục thực tế ~15 A khi có quạt | ⚠️ đủ trung bình, sát với đỉnh → đo bằng INA219; phương án B: 2 buck (trước/sau) |
| **LM2596 (5 V, 3 A)** | ESP32-S3 + camera < 0.6 A | ✅ |
| **MPU6050 / ICM-20948** | I2C 0x68; Leika hỗ trợ | ✅ |
| **INA219** | I2C 0x41 (A0 = 1, tránh 0x40 của PCA9685 — theo tài liệu Leika); shunt 0.01 Ω cho dải 30 A | ✅ |

## 2. Sơ đồ khối và phân phối nguồn
```
LiPo 2S 3000 mAh 25C ─ XT60 ─ cầu chì 25 A ─ công tắc tổng ─┬─ INA219 (shunt) ─ MOSFET/relay cắt servo (GPIO) ─ Buck SZBK07 6.5 V ─ thanh phân phối V+ / GND
                                                              │                                                       ├─ nhánh trước-trái (3 servo) ─ dây 18 AWG
                                                              │                                                       ├─ ... 4 nhánh, mỗi nhánh cầu chì 10 A (tuỳ chọn)
                                                              └─ LM2596 5.0 V ─ ESP32-S3 (5V) ─ 3V3 ─ PCA9685 VCC, IMU, INA219
GND chung: pin – buck – LM2596 – PCA9685 – ESP32 (một điểm sao tại thanh GND)
Tín hiệu servo: PCA9685 CH0..11 → servo (chỉ dây tín hiệu + GND), V+ servo lấy từ thanh phân phối
```

## 3. Tính dòng – công suất (ước tính, phải đo lại)
| Trường hợp | Cách tính | Dòng servo (6.5 V) |
|---|---|---|
| Đứng yên | mô-men ~16% kẹt → ≈ 0.16 × 2.8 A × 12 | ≈ 5 A |
| Trot (mô phỏng, trung bình) | gối 42%, hông 36%, abad 10% kẹt → (0.42+0.36+0.10) × 2.8 × 4 | ≈ 10 A |
| Đỉnh khi bước | nhiều servo cùng chạm 75% | ≈ 15–20 A |
| Kẹt toàn bộ (sự cố) | 12 × 2.8 A | ≈ 34 A → phải có cầu chì |

- Công suất servo trung bình khi trot ≈ 6.5 V × 10 A = 65 W → phía pin ≈ 65 / 0.9 / 7.4 ≈ **9.8 A**.
- Thời gian chạy ước tính với pin 3000 mAh (dùng 80%): 2.4 Ah / 9.8 A ≈ **15 phút trot**, ~30 phút đứng/crawl.

## 4. Tiết diện dây
| Đoạn | Dòng thiết kế | Dây (silicone) |
|---|---|---|
| Pin → cầu chì → buck | 25 A | 14 AWG (2.1 mm²) |
| Buck → thanh phân phối | 20 A | 14–16 AWG |
| Thanh → mỗi nhánh chân (3 servo) | 3 × 2.8 = 8.4 A kẹt | 18 AWG (0.82 mm²) |
| Dây servo (zin) | ≤ 2.9 A | 22 AWG (dây kèm servo) |
| Logic 5 V | < 1 A | 22–24 AWG |

## 5. Bảo vệ
- Cầu chì lưỡi 25 A ngay sau pin (bảo vệ ngắn mạch dây chính).
- MOSFET/relay cắt riêng nguồn servo (theo Kubina) — ESP32 tắt servo khi ngã, khi pin yếu, khi mất kết nối.
- **BMS:** không lắp BMS trong pin 2S (dòng đỉnh 20–35 A dễ làm BMS ngắt / hỏng — bài học spot_micro_demo). Thay bằng: sạc cân bằng, còi báo áp từng cell, INA219 + firmware cắt tải ở 3.5 V/cell khi có tải.
- Tụ 1000–2200 µF/16 V tại thanh phân phối servo (dập sụt áp khi đỉnh dòng).
- Diode TVS/tụ gốm gần ESP32; GND kiểu sao.

## 6. Bảng kết nối (đề xuất — kiểm theo sơ đồ chân board thật trước khi hàn)
| Tín hiệu | ESP32-S3 GPIO | Thiết bị |
|---|---|---|
| I2C SDA / SCL | 47 / 21 (env Leika `esp32-s3-n8r2`) | PCA9685 0x40, MPU6050 0x68, INA219 0x41 |
| SERVO_EN | GPIO 14 (đề xuất) | cổng MOSFET cắt nguồn servo |
| HC-SR04 TRIG / ECHO | GPIO 4 / 5 (ECHO qua cầu chia 1 kΩ / 2 kΩ — 5 V → 3.3 V) | cảm biến khoảng cách |
| WS2812 | GPIO 48 (đề xuất) | đèn trạng thái |
| PCA9685 CH0–11 | — | thứ tự Leika: FR(abad,hip,knee), FL, RR, RL |

## 7. Trạng thái
Đã: chọn linh kiện + tính toán trên giấy. **Chưa:** sơ đồ nguyên lý (KiCad), đo dòng thật, thử nhiệt servo. Không đặt mua trước khi đo servo thật và xác nhận board ESP32-S3 cụ thể.

## 8. Bố trí trong CAD v2.2 (10/12/2026) và danh sách linh kiện điện – cơ điện cần có

Linh kiện điện tử/cơ điện **theo repo chính Leika** (firmware dùng lại được) + các phần bảo vệ mình thêm (bài học Kubina, spot_micro_demo). Mỗi món đều có khối giữ chỗ trong Fusion (khối lượng ước tính) và đã kiểm không chồng lấn:

| Linh kiện | Số lượng | Theo | Vị trí trong CAD (body Fusion) |
|---|---|---|---|
| Servo 25 kg·cm cỡ chuẩn (DS3225-class) | 12 | đã chốt | 4 abad trong thân, 4 hông trong vai, 4 gối trong đùi |
| Horn nhôm 25T | 12 | Leika/Kubina | `*_horn_25T` |
| ESP32-S3 DevKitC | 1 | Leika | `ESP32_S3_DevKitC`, sàn dưới |
| PCA9685 (I2C 0x40) | 1 | Leika | `PCA9685`, sàn dưới, cạnh −y (gần cửa cắm 12 giắc servo) |
| MPU6050 / ICM-20948 (I2C 0x68) | 1 | Leika | `IMU_MPU6050`, sàn dưới, gần tâm thân |
| INA219 (I2C 0x41) | 1 | Leika | `INA219_current_sensor`, sàn trên, cạnh +y |
| Buck SZBK07 20 A → 6.5 V (nguồn servo) | 1 | Leika/Kubina | `buck_SZBK07_20A`, sàn trên, quạt dưới khe thoát nhiệt nắp |
| Buck LM2596 → 5 V (logic) | 1 | Leika | `LM2596_5V`, sàn dưới |
| Module MOSFET cắt nguồn servo (≥ 30 A) | 1 | Kubina | `MOSFET_servo_cutoff`, sàn trên |
| LiPo 2S 3000 mAh ≥ 25C | 1 | Leika | `battery_LiPo_2S_3000`, đáy thân |
| Cầu chì lưỡi mini 25 A + đế | 1 | thêm | `fuse_holder_ATM_25A`, khoang sau, ngay sau cổng pin |
| Công tắc tổng KCD1 (≥ 15 A) | 1 | thêm | `switch_rocker_KCD1_main`, mặt sau đuôi |
| XT60 gắn panel (cổng sạc) + **cầu chì lưỡi 10 A riêng** trên dây sạc | 1 + 1 | thêm (D-034) | `xt60_panel_charge`, mặt sau đuôi; cầu chì sạc nằm sát cổng, trong đuôi |
| NTC 10 kΩ (B3950) dán mặt pin + điện trở 10 kΩ | 1 | thêm (D-034) | dây đi theo dây pin → ADC ESP32-S3; firmware cắt sạc/báo động khi > 45 °C [ngưỡng ước tính, theo datasheet pin] |
| Cổng balance JST-XH 3P gắn panel | 1 | thêm | `jst_xh3_balance_port`, mặt sau đuôi |
| Tụ 2200 µF / 16 V low-ESR | 1 | Kubina | `capacitor_2200uF_16V`, sàn dưới, ngay tại cút phân phối |
| Cút nối phân phối Wago 221-415 (V+ / GND servo) | 2 | thêm | `power_distribution_block`, sàn dưới |
| Camera + HC-SR04 | tuỳ chọn | Leika | đầu (`camera_lens`, `ultrasonic_HC_SR04`) |
| Ổ bi 625ZZ | 8 | Kubina (Leika dùng 12) | 4 trục abad sau, 4 hông ngoài |
| Bu lông M5×20 + đai ốc M5 nylock + ống đệm | 4 bộ | thêm (K1) | trục abad sau |
| Chốt Ø5×14 m6 | 4 | thêm (K8) | trục hông ngoài |
| Insert ren nóng M3 | ~80 | thêm (D-020) | mọi lỗ ren trong PETG |

Đường nguồn trong CAD: pin (đáy) → cầu chì 25 A (khoang sau) → công tắc (đuôi) → INA219 → MOSFET → buck 20 A (sàn trên) → cút phân phối + tụ (sàn dưới) → 4 nhánh servo; nhánh logic tách sau công tắc → LM2596 → ESP32-S3. Cổng sạc XT60 ở đuôi nối vào dây pin **qua cầu chì 10 A riêng** (sạc khi công tắc OFF), cổng balance JST-XH nối thẳng các cell (dòng nhỏ, có điện trở bảo vệ trong sạc) — **[chưa kiểm sơ đồ]**, phải vẽ sơ đồ nguyên lý trước khi hàn và trước khi in đuôi.

Tuyến dây servo chân: xem `02_DESIGN/CAD_AUDIT_v2_2.md` §8 và ảnh `cad/v2_2/images/TNQ12_v2_2_wire_route_FL_*.png`.

## 8b. CAD v2.3 (16/12/2026, D-047): mô hình linh kiện thật thay khối giữ chỗ

| Body Fusion (base) | Linh kiện | Kích thước dùng | Nguồn kích thước |
|---|---|---|---|
| `ESP32_S3_DevKitC1_PCB`, `ESP32_S3_WROOM1_module`, `ESP32_S3_USB_x2` | ESP32-S3-DevKitC-1 (N8R8/N16R8) | PCB 62.74 × 25.4; module 18 × 25.5 × 3.1 | bản vẽ PCB Espressif (PCB_ESP32-S3-DevKitC-1_V1); module: datasheet WROOM-1 [cần đối chiếu] |
| `perfboard_70x30_ESP32_carrier`, `header_female_2x22_ESP32` | tấm PCB đục lỗ 7 × 3 cm + 2 hàng header cái 22 chân | 70 × 30 × 1.6; header cao 8.5 | DevKitC-1 **không có lỗ bắt vít** → cắm trên tấm đục lỗ bắt 4 cột M2.5; đi dây I2C/SERVO_EN trên tấm này |
| `PCA9685_*` (5 body) | Adafruit #815 | 62.5 × 25.4 × 3 (không header); 9 g có header | trang sản phẩm Adafruit |
| `LM2596_*` (5 body) | module LM2596 5 V | 43 × 21, cao ~14 | mô tả shop phổ biến [cần đo] |
| `GY521_*`, `MPU6050_chip` | GY-521 | 16 × 21 | [ước tính, cần đo] |
| `INA219_*` (4 body) | module INA219 | 25.5 × 22.3 (giữ v2.2) | dời y 28…50.3 |
| `SZBK07_*` (5 body) | buck 20 A 300 W | ~60 × 54.2 × 28 | mô tả shop ("SZBK07 compatible") → sàn trên khoét lõm 1.5 mm, khe nắp 0.5 mm ⚠️ |

Khối lượng mỗi cụm giữ theo ước tính v2.2 (cụm ESP32 10 → 15 g). Chồng lấn toàn lắp ráp = 0 (Fusion, 16/12). Ảnh: `cad/v2_3/images/TNQ12_v2_3_interior_*.png`.

## 9. Rủi ro điện — kiểm TRƯỚC khi đấu nối/cấp nguồn (bạn phải tự đo)

| # | Rủi ro | Hậu quả | Bạn phải làm/đo |
|---|---|---|---|
| E1 | **Dòng servo qua chân 5 V của ESP32 hoặc đường V+ mảnh của PCA9685** | cháy mạch | V+ servo chỉ lấy từ cút phân phối sau buck 20 A; PCA9685 chỉ nối tín hiệu + GND; **không** nối V+ servo vào chân 5V/VIN của ESP32 |
| E2 | Ngược cực XT60 / JST-XH | cháy buck, pin | đo cực tính bằng đồng hồ trước khi cắm lần đầu; đánh dấu đỏ/đen |
| E3 | Buck chưa chỉnh (SZBK07 có thể ra > 7.4 V) | hỏng cả 12 servo một lúc | chỉnh buck **không tải** tới 6.5 V, đo đồng hồ, khoá biến trở, rồi mới nối servo |
| E4 | Dòng đỉnh 15–20 A (kẹt toàn bộ ~34 A) | nóng dây, sụt áp làm ESP32 reset | dây 14 AWG đoạn pin–buck, 18 AWG mỗi nhánh chân; tụ 2200 µF tại cút; đo dòng đứng và dòng trot bằng INA219 |
| E5 | **Pin LiPo**: xả sâu, chọc thủng, sạc sai; **pin nằm đáy thân, lấy ra mất 15–20 phút** | cháy | quy trình sạc (D-034): công tắc OFF → cắm XT60 (có cầu chì 10 A) + JST-XH → sạc cân bằng ≤ 1C → **chỉ sạc khi có người**, robot đặt trong túi/hộp chống cháy, trên nền không cháy; NTC > 45 °C hoặc pin phồng → rút sạc; cắt tải 3.5 V/cell; pin không bị cạnh sắc/vít ép (khe 0.5 mm — lót mút) |
| E6 | Servo quay hết hành trình khi chưa hiệu chuẩn | chân đập vào thân, gãy chi tiết in | cấp nguồn servo lần đầu khi **robot treo trên giá**, horn chưa lắp; hiệu chuẩn theo mike4192 rồi mới lắp horn |
| E7 | Mất GND chung | servo giật, tín hiệu sai | GND hình sao tại cút phân phối; đo thông mạch GND pin – buck – PCA9685 – ESP32 |
| E8 | Nhiệt servo khi trot lâu (RMS gối 43–49 % mô-men kẹt trong mô phỏng có giới hạn mô-men theo tốc độ) | servo cháy cuộn dây | đo nhiệt độ vỏ sau 5 phút; giới hạn ≤ 0.15 m/s khi thử đầu tiên |
| E9 | Buck SZBK07 chưa đặt giới hạn dòng (module CC/CV) | cháy buck trước cầu chì 25 A | chỉnh CC ≈ 15 A [ước tính, theo datasheet module] khi chỉnh áp E3 |
| E10 | Cắt áp thấp chỉ trong firmware và chỉ cắt servo → ESP32 + LM2596 vẫn rút pin khi quên tắt | xả sâu, hỏng pin | dùng còi báo áp cell (đã có trong BOM) cắm cổng balance; luôn tắt công tắc tổng sau khi dùng |
| E11 | MOSFET cắt servo ở phía âm (low-side) trong khi PWM + GND tín hiệu vẫn nối → servo được cấp ngược qua dây tín hiệu | servo chạy bất thường khi "đã cắt" | dùng cắt **phía dương (high-side)** hoặc module MOSFET có cách ly; ghi rõ trong sơ đồ |
| E12 | Nạp firmware qua USB khi pin đang bật → dòng ngược vào đường 5 V | hỏng cổng USB/LM2596 | tắt công tắc tổng khi cắm USB, hoặc diode Schottky ở ngõ ra LM2596 |
