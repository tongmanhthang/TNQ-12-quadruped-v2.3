# Tính toán thiết kế TNQ-12 v1 (làm TRƯỚC khi chốt CAD)

Ký hiệu: **[datasheet]** số liệu nhà sản xuất; **[shop]** mô tả người bán; **[tính]** tính tay/script, tái lập được; **[mô phỏng]** MuJoCo; **[ước tính]** chưa đo, phải kiểm tra khi có hàng.

## 1. Servo — xác định đúng loại
Mô tả shop (0.15 s/60° @5 V, 0.13 s/60° @6.8 V, 25 kg) **trùng thông số DSSERVO DS3225** (21 kg·cm @5 V, 25 kg·cm @6.8 V, 4.8–6.8 V, 25T, 40×20×40.5 mm) → coi là servo loại DS3225 (có thể là hàng tương đương). Datasheet DS3225 chính hãng ghi cao hơn (24.5/28 kg·cm, dòng kẹt 2.1 A @5 V, 2.9 A @6.8 V, 60 g) — **ta dùng số thấp hơn (25 kg·cm) để an toàn**.

| Thông số | Giá trị dùng để thiết kế | Nguồn |
|---|---|---|
| Mô-men kẹt | 25 kg·cm = 2.45 N·m @6.8 V; ~23 kg·cm @6.0 V | [shop]/[datasheet], 6.0 V [tính, nội suy] |
| Tốc độ không tải | 0.13 s/60° @6.8 V (8.1 rad/s) | [shop] |
| Dòng kẹt | ~2.9 A/servo @6.8 V | [datasheet DS3225] |
| Điện áp | 4.8–6.8 V → **cấp 6.5 V** qua buck (pin 2S đầy 8.4 V sẽ làm hỏng servo) | [datasheet] |
| Kích thước | 40 × 20 × 40.5 mm, 25T, ~60–67 g | [datasheet] |
| Kích thước lắp (tai bắt vít, vị trí trục) | tai dài 54.5, lỗ cách 49.5 × 10, tai dày 2.5, trục lệch 10 mm khỏi tâm | **[ước tính – servo cỡ chuẩn, PHẢI ĐO]** |

**Nguyên tắc chọn tải:** tải liên tục ≤ 40% mô-men kẹt (≈ 0.98 N·m), đỉnh ≤ 75% (1.84 N·m). Mô phỏng dùng giới hạn 1.84 N·m.

## 2. Ngân sách khối lượng v1 (mục tiêu ≤ 2.45 kg)

| Hạng mục | kg | Ghi chú |
|---|---|---|
| 12 servo | 0.75 | 62 g/chiếc |
| 12 horn kim loại 25T | 0.10 | |
| 12 ổ bi 625ZZ + trục | 0.07 | |
| Nhựa in (PETG/PLA 25–30% infill) | 0.85 | Kubina (MG996R, nhỏ hơn) dùng 884 g kể cả vỏ trang trí [đọc file xlsx] → ta in vỏ mỏng |
| Pin LiPo 2S 3000 mAh | 0.17 | |
| Điện tử + dây + vít | 0.30 | ESP32-S3, PCA9685, buck 20 A, LM2596, IMU, INA219, relay, XT60 |
| **Tổng** | **2.24–2.45** | [ước tính] → cân thật từng nhóm khi lắp |

## 3. Chọn kích thước chân — nghiên cứu 5 phương án
Script: `02_DESIGN/calc/design_study.py` → `design_study_results.csv`. Mỗi phương án: tính tĩnh + mô phỏng dáng đi trot gốc (chưa RL) 10 s ở 0.1 và 0.2 m/s × 3 pha khởi đầu (6 lần chạy).

| Phương án | abad/đùi/cẳng (mm) | L×W | kg | Gối tĩnh 2 chân (N·m / % kẹt) | Gối TB khi đi (N·m) | % thời gian chạm giới hạn | v thực/v lệnh | Ngã |
|---|---|---|---|---|---|---|---|---|
| A Spot Micro chuẩn (Leika/Kubina) | 60.5/111.2/118.5 | 207.5×78 | 2.40 | 0.80 / 33% | 1.04 | 8.9% | 0.90 | 0/6 |
| B TNQ-12 v0 | 60/120/130 | 230×100 | 2.75 | 0.96 / 39% | 1.08 | 10.8% | 0.90 | 0/6 |
| C | 62/115/125 | 220×90 | 2.45 | 0.84 / 34% | 1.07 | 14.0% | 0.73 | 0/6 |
| D (C nặng hơn) | 62/115/125 | 220×90 | 2.80 | 0.96 / 39% | 1.10 | 12.7% | 0.82 | 0/6 |
| E — chốt sơ bộ | 60/120/130 | 230×86 | 2.45 | 0.86 / 35% | 1.02 | 7.9% | 0.96 | 0/6 |
| **F — CAD v1 cuối** (sau kiểm tra va chạm) | **72/120/130** | **230×86** | **2.23** | **0.78 / 32%** | 1.04 | 14.3% | 0.65 | 0/6 |

Nhận xét [nhận định]: các phương án chênh nhau không lớn — **khối lượng và độ êm của dáng đi quyết định nhiều hơn chiều dài chân**. E giữ chân 120/130 (to hơn Spot Micro ~8–10% đúng ý bạn) nhưng thu thân lại W = 86 mm và giảm khối lượng → tốt nhất trong 5 phương án. Đỉnh mô-men vẫn chạm giới hạn ~8% thời gian ở dáng đi mở → RL có phạt mô-men sẽ giảm tiếp (lần chạy thử trước: giảm rõ rệt).

**Vì sao từ E sang F:** khi vẽ chi tiết thật, kiểm tra va chạm trên Fusion cho thấy đùi (chứa servo gối cao 40.5 mm, vỏ đùi dày 44 mm) quét vào thành thân khi đứng. Chồng chi tiết từ trục abad ra mặt phẳng chân: servo hông + horn 3 mm + vỏ đùi 44 mm + horn gối 3 mm + nửa cẳng 7 mm → mặt trong đùi phải cách tâm ≥ 61 mm (thân rộng 2×57 mm, khe 4 mm) : mặt trong đùi = 43 + d − 54 ≥ 61 ⇒ **d ≥ 72 mm**. Khối lượng tính lại từ thể tích CAD còn 2.23 kg.
F có mô-men tĩnh tốt nhất, nhưng dáng đi mở (thông số chỉnh cho bản cũ) chỉ đạt 65% vận tốc lệnh và chạm giới hạn 14% thời gian → **việc tiếp theo trên Ubuntu: chỉnh lại dáng đi gốc (vị trí đặt chân, tần số) và huấn luyện PPO có phạt mô-men** — kết quả nào cũng phải ghi lại.

Công thức tĩnh [tính]: lực mỗi chân khi trot (2 chân chống) F = m·g/2; mô-men gối = F × (khoảng cách ngang gối–bàn chân) = F·l1·sin(q_hip); mô-men abad = F × lệch abad d.

## 4. Thông số chốt v1

| Thông số | Giá trị |
|---|---|
| Khớp abad (hông ngang) | (±115, ±43, 0) mm so với tâm thân → L = 230, W = 86 |
| Lệch abad → mặt phẳng chân | **72 mm** (Spot Micro 60.5; tăng để đùi không chạm thân — kiểm bằng interference Fusion) |
| Đùi / cẳng | 120 / 130 mm |
| Đệm chân | cầu Ø24 mm, TPU |
| Đứng | tâm bàn chân thấp hơn hông 205 mm → **tâm thân cao 217 mm so với sàn** |
| Góc khớp khi đứng (URDF) | abad 0, hip +0.638 rad (36.55°), knee −1.220 rad (−69.89°) |
| Khối lượng (CAD v1) | 2.23 kg = thân 1.06 + 4 × (vai 0.110 + đùi 0.151 + cẳng 0.032) |
| Kiểm tra va chạm Fusion | 0 va chạm giữa các chi tiết khác nhau ở: đứng, abad ±0.45 rad, chân vươn trước, chân duỗi sau, gập nằm |
| Tầm với tối đa | 250 mm; dải chiều cao thân theo cách tính Leika (45–90% tầm với): 112–225 mm |
| Sải tối đa dùng cho gait | 90 mm |
| Giới hạn khớp (URDF) | abad ±0.60, hip −1.50…2.20, knee −2.60…−0.35 rad |

## 5. Hình học IK — tương thích firmware Leika
Leika `legIK` dùng `{coxa, coxa_offset, femur, tibia, L, W}` với hệ trục x trước, **y lên**, z ngang [mã `kinematics.h`]. TNQ-12 v1 ↔ `KinConfig{0.072f, 0.0f, 0.120f, 0.130f, 0.230f, 0.086f, false}` (coxa_offset = 0 như biến thể Mini). Khi chuyển sang firmware phải đổi trục (URDF y-trái, z-lên ↔ Leika y-lên, z-ngang) và lập bảng `JointModel` (direction, center_angle) theo cách lắp servo thật — làm ở giai đoạn phần cứng.

## 6. Nguồn điện
- Dòng kẹt lý thuyết 12 × 2.9 A = 35 A; khi đi thực tế ước tính trung bình 4–8 A, đỉnh 12–18 A **[ước tính, phải đo bằng INA219]**.
- Buck servo: SZBK07 20 A (Kubina, Leika khuyên dùng) đặt 6.5 V, có quạt; nếu đo thấy đỉnh > 15 A kéo dài → tách 2 buck (trước/sau).
- Pin 2S 3000 mAh ≥ 25C (75 A) đủ dư; thời gian chạy ước tính 20–35 phút.

## 7. Việc phải đo khi có servo thật (cập nhật vào `robotdog/config.py` và Fusion User Parameters)
1. Thước kẹp: dài/rộng/cao thân, chiều dài tai, khoảng cách 4 lỗ, đường kính lỗ, độ dày tai, chiều cao từ đáy tới mặt dưới tai, vị trí tâm trục so với đầu servo, chiều cao trục.
2. Horn kim loại đi kèm: đường kính, độ dày, đường kính vòng lỗ vít.
3. Cân 1 servo + 1 horn.
4. Đo mô-men thực: treo tải ở cánh tay đòn 10 cm, tăng dần tới khi servo không giữ được (ở 6.5 V).
