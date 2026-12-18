# Phần cứng TNQ-12 (làm sau khi xong mô phỏng)

> **Số liệu mới nhất:** linh kiện, tính dòng, cỡ dây, bảo vệ → `02_DESIGN/ELECTRONICS.md`; servo → `02_DESIGN/SERVO_INTERFACE_SPEC.md`; BOM → `BOM.csv`. Mục 3 bên dưới là phân tích cũ (robot 2.75 kg, CAD v0) giữ lại để đối chiếu. Mục 2 (an toàn) vẫn áp dụng.

## 1. Danh sách linh kiện đề xuất (theo Leika + Kubina)

| Linh kiện | Đề xuất | Ghi chú |
|---|---|---|
| Vi điều khiển | ESP32-S3 N8R8 (có camera càng tốt) | firmware Leika hỗ trợ sẵn (`esp32-wroom-camera`, `esp32-s3-n8r2`) |
| Driver servo | PCA9685 16 kênh, I2C | **không** cho dòng servo đi qua đường mạch mảnh của board |
| Servo | 12 × 25 kg (đã chọn) | xem mục 3 về mô-men |
| IMU | ICM-20948 / BNO055 / MPU6050 | Leika tự nhận ở lúc khởi động |
| Nguồn servo | Buck SZBK07 20 A đặt ~6.8 V | servo ghi DC 4.8–7.4 V; pin 2S sạc đầy 8.4 V **vượt** 7.4 V → bắt buộc hạ áp |
| Nguồn logic | Buck LM2596/XL4015 đặt 5 V | cho ESP32 + cảm biến |
| Pin | LiPo 2S (7.4 V) ≥ 3000 mAh, xả ≥ 20C, hoặc 2S2P 18650 | |
| Ngắt nguồn | Công tắc tổng + relay/MOSFET ngắt riêng nguồn servo | theo Kubina |
| Đo dòng/áp | INA219 (Leika hỗ trợ) hoặc ACS712 30 A | để ngắt khi pin yếu |
| Cơ khí | ổ bi 625ZZ ×12, vít M2/M3, đệm chân cao su | |

## 2. An toàn — đọc trước khi đấu nối/cấp nguồn
1. **Cực tính:** jack XT60 cho pin; đo cực bằng đồng hồ trước khi cắm. Thêm cầu chì 15–20 A sau pin.
2. **Chỉnh buck trước khi nối tải:** cấp nguồn cho buck không tải, vặn biến trở tới 6.8 V (servo) / 5.0 V (logic), **đo bằng đồng hồ**, rồi mới nối.
3. **Chung mass (GND):** GND pin, buck servo, buck 5 V, PCA9685, ESP32 phải nối chung.
4. **Dòng lớn:** dây nguồn servo ≥ 16 AWG, chia nhánh song song; không lấy nguồn servo qua chân V+ của mạch PCA9685 nếu đường mạch mảnh.
5. **Lần đầu cấp nguồn servo:** treo robot lên giá (chân không chạm đất), để servo ở chế độ tắt PWM, bật dần từng kênh, theo dõi dòng; có tay ở công tắc ngắt.
6. **Hiệu chuẩn trước khi lắp horn:** đưa servo về 90° bằng firmware rồi mới gắn horn — lắp sai có thể làm chân tự đập vào thân.
7. **LiPo:** không xả dưới 3.3 V/cell (6.6 V cho 2S), sạc bằng sạc cân bằng, có túi chống cháy, không sạc khi vắng người; pin phồng thì bỏ.
8. **Nhiệt:** servo nóng tay sau 2–3 phút đứng là dấu hiệu quá tải.

**Bạn phải tự đo:** điện áp ra 2 buck, cực tính pin, dòng không tải và dòng khi đứng của toàn robot, nhiệt độ servo sau 5 phút.

## 3. Mô-men servo 25 kg đủ không? — kết quả mô phỏng (ước tính)
Giả định: robot 2.75 kg, servo 25 kg.cm = 2.45 N.m (chưa rõ ở điện áp nào), mô phỏng cho dùng tối đa 75% = 1.84 N.m.

| Trạng thái (mô phỏng, dáng đi gốc) | |τ| trung bình khớp gối | |τ| trung bình khớp hông |
|---|---|---|
| Đứng yên 4 chân | ≈ 0.48 N.m (≈ 20% mô-men kẹt) | ≈ 0.06 N.m |
| Đi trot 0.15–0.30 m/s, nhấc chân 30 mm | ≈ 1.0–1.24 N.m (≈ 41–51%) | ≈ 0.7–0.8 N.m |

Khớp gối chạm giới hạn 1.84 N.m khoảng 12–31% thời gian khi đi. **Kết luận [suy luận]:** servo 25 kg đi được nhưng biên an toàn mỏng. Cách tăng biên (chọn 1–2):
- Giảm khối lượng xuống ≤ 2.4 kg (in thân thưa, pin nhỏ hơn);
- Đứng cao hơn (cánh tay đòn gối nhỏ hơn: 205 mm → 220 mm giảm ~20% mô-men tĩnh);
- Dùng servo 30–35 kg cho 4 khớp gối;
- Đo mô-men thật của servo đã mua (treo tải ở cánh tay đòn đã biết) rồi đưa số thật vào `config.py`.

## 4. Chuyển phần mềm sang robot thật (giai đoạn sau)
- Nạp firmware Leika lên ESP32-S3, thêm biến thể động học với kích thước TNQ-12 (`coxa=0.060, femur=0.120, tibia=0.130, L=0.230, W=0.100` — kiểm tra lại quy ước trục của Leika trước khi dùng).
- Leika có `export_policy.py` chuyển chính sách PPO thành header C cho ESP32; chính sách của TNQ-12 cũng là MLP nhỏ nên có thể làm tương tự (cần kiểm tra lại khi tới bước này).
