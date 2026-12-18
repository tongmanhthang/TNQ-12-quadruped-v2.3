# Đánh giá kỹ thuật CAD TNQ-12 v2.3 (16/12/2026)

Phạm vi: những gì **đổi** so với v2.2 (`CAD_AUDIT_v2_2.md` vẫn đúng cho phần không đổi: thân, vai, servo abad/hông, pin, đầu, đuôi).
> ⚠️ **Đọc mục 10 trước**: bản này đã sửa theo rà soát độc lập; số ở mục 10 thay số cũ ở các mục 1–4.

Nguồn: document Fusion "quadruped-hound robot" (timeline 1682, **chưa lưu** — Thắng tự lưu), `cad/v2_3/TNQ12_v2_3.f3d`.
Ký hiệu độ tin cậy: **[đo CAD]** đo trên mô hình · **[tính]** tính tay/script · **[ước tính]** giả định chưa đo · **[chưa kiểm]**.

## 0. Thay đổi và lý do

| # | Thay đổi | Lý do (yêu cầu Thắng 16/12) | Quyết định |
|---|---|---|---|
| 1 | Servo gối dời từ khớp gối lên **z −58 mm** trên đùi; truyền xuống gối bằng **tay quay r 22 + thanh đẩy hình bình hành** (tỉ lệ 1:1) | đùi quá dày: 54 mm (gồm horn). Servo cao 36 mm theo trục quay nằm ngang trong đùi → chỉ mỏng vách được tới ~46 mm | D-044 |
| 2 | Đùi vẽ lại bằng spline cong: **thân dưới 29 mm (= 2/3 của 44 mm)**, hộp servo trên 40 mm, bắp sau lồi | dáng chân chó, bớt nhựa | D-045 |
| 3 | Cẳng vẽ lại: cong, dày 12 mm, có lỗ chốt tay đòn | dáng, nhận mô-men qua thanh đẩy | D-045 |
| 4 | Đệm chân TPU cầu **R15** + cổ R9 (v2.2: R12) | "đệm thịt hơn" | D-046 |
| 5 | Trục gối mới: bu lông vai ISO 7379 Ø5 × 45 trong **2 ổ 625ZZ** ở đùi + ống đệm 8/5.1 | servo không còn nằm ở gối | D-044 |
| 6 | Chốt thanh đẩy **ISO 7379 Ø4-M3**, moay-ơ tay quay R5.5 phía thanh | kết quả tính bền + quét chuyển động | D-048 |
| 7 | **Linh kiện điện tử thật** thay khối giữ chỗ; sàn trên khoét lõm 1.5 mm dưới buck | "đưa linh kiện thật vào thẳng robot" | D-047 |

Kiến trúc so với repo chính: firmware/điện tử vẫn theo **SpotMicroESP32-Leika** (ESP32-S3, PCA9685 0x40, I2C SDA 47/SCL 21, thứ tự kênh FR-FL-RR-RL). Leika/SpotMicro đặt servo gối **ở gối**; v2.3 dời lên đùi — khác cơ khí, nhưng **góc gối = góc servo** (1:1) nên IK và firmware Leika dùng lại được, chỉ đổi hằng số lắp horn khi hiệu chuẩn.

## 1. Khối lượng, trọng tâm [đo CAD + MJCF]

| Link | v2.2 (g) | v2.3 (g) | Ghi chú |
|---|---|---|---|
| base | 1194.2 | 1193.5 | điện tử thật (giữ khối lượng ước tính từng cụm) − lõm sàn trên |
| vai (×4) | 135.4 | 135.4 | không đổi |
| đùi (×4) | 179.2 | **181.8** | nhựa 112.7 → 93.8 g; +2 ổ 625ZZ (14.5 g), tay quay + thanh + chốt (7 g) |
| cẳng (×4) | 36.6 | **47.3** | trục gối thép 9.4 g, đệm R15 8.4 g |
| **Tổng CAD** | 2599.2 | **2651.6** | +52 g (+2.0 %) |
| Tổng URDF (+0.12 kg dây/vít) | 2.719 kg | **2.772 kg** | `check_urdf.py` 11/11 PASS |

- Quán tính đùi quanh trục hông (Iyy tại khớp): 1.44 → **0.81 ×10⁻³ kg·m² (−44 %)** — chân vung nhẹ hơn, servo hông đỡ tải động.
- Quán tính cẳng quanh trục gối: 2.14 → 2.76 ×10⁻⁴ kg·m² (+29 %, trục thép + đệm lớn).
- Trọng tâm toàn robot ở tư thế đứng: x −11.8 mm, y +0.1 mm so với gốc thân, cao 197 mm → `stance_x_shift` = −12.0 mm (D-049); đa giác chống x −127…103 mm, y ±115 mm.
- Mô-men khớp khi đứng yên 2 s (MJCF v2.3): gối 0.43–0.45 N·m (**18–19 % mô-men kẹt 2.38 N·m [ước tính]**), abad 0.37–0.39, hông 0.01–0.02 N·m.
- Tải servo khi trot (mechanics_check) **chưa chạy lại cho v2.3** — là mô phỏng nên để Code chạy trên Ubuntu (`HOP_THU`).

## 2. Cơ cấu gối thanh đẩy [tính + quét hình học]

Hệ đùi (mm): trục hông (0, 0), trục servo gối (0, −58), trục gối (0, −120). β = −q_knee (URDF) ∈ [0.35, 2.60] rad.
- Tay quay trên (gắn horn tròn 25T trên trục servo) và tay đòn dưới (lỗ chốt trên cẳng tại (2.10, −21.90) hệ cẳng) cùng bán kính r = 22 mm và cùng góc θ = β + δ, δ = 0.0958 rad → tứ giác luôn là **hình bình hành**, thanh đẩy dài 62 mm luôn song song đùi.
- Điểm chết khi θ = 0 hoặc π (tay quay thẳng hàng với thanh). Trên toàn hành trình θ ∈ [0.446, 2.696] rad → cách điểm chết **25.5°** mỗi phía; sin θ nhỏ nhất 0.431.
- Lực thanh đẩy F = τ / (r sin θ): **189 N** ở giới hạn mô phỏng 1.79 N·m, **251 N** khi kẹt servo 2.38 N·m (xấu nhất, gần biên hành trình). Tư thế đứng θ = 1.31 rad: F ≈ 20 N.
- Trục ra servo gối giờ chỉ chịu lực hướng kính của thanh đẩy (không còn chịu uốn từ lực bàn chân như v2.2, D-038): ước tính mô-men uốn trục ≤ F × ~8 mm = 1.5 N·m ở trường hợp xấu nhất, ~0.3 N·m khi trot [ước tính] — cần đo độ rơ khi có servo.

Lắp: tay quay nhôm 2.5 mm bắt 2 vít M3 lên **horn tròn nhôm 25T** của servo (BOM); thanh đẩy nằm giữa mặt ngoài đùi (u 12.5) và tay quay/cẳng; mặt phẳng: tay quay u 4.5–7, thanh u 7.5–10, cẳng u ±6 (u = phía trong).

## 3. Độ bền, độ võng [tính — `02_DESIGN/calc/linkage_strength_v2_3.py`, `results/strength_v2_3.json`]

Vật liệu dùng giá trị tham khảo (Al 6061-T6 chảy 276 MPa; bu lông 8.8; PETG in dọc lớp 20 MPa) — **chưa thử mẫu thật**.

| Chi tiết | Trường hợp xấu nhất | Giá trị | SF |
|---|---|---|---|
| Thanh đẩy Al 6 × 2.5 | kéo tại lỗ, kẹt servo | 25.8 MPa | 10.7 |
| Thanh đẩy | mất ổn định Euler (2 đầu khớp, 62 mm) | 251 N / Pcr 1384 N | 5.5 |
| Chốt vai Ø4 (công-xôn 3 mm) | uốn, kẹt servo | 120 MPa | 5.3 |
| Tay quay Al 2.5 × 8 | uốn tại mép moay-ơ | 66.9 MPa | 4.1 |
| Lỗ insert chốt dưới trong cẳng PETG | ép mặt | 10.5 MPa | 2.9 ⚠️ |
| 2 ổ 625ZZ gối (mỗi ổ) | hướng kính (thanh + 40 N đất) | 146 N / C0r ~670 N [catalogue tham khảo] | 4.6 |
| Đùi thân dưới 20.5 × 29 | uốn do mô-men hông 1.79 N·m | 0.9 MPa | 22 |
| Cẳng tại chốt 20 × 12 | uốn trong mặt phẳng chân | 1.9 MPa | 10.7 |
| Cẳng 20 × 12 | uốn NGANG do lực bên 12 N [ước tính] | 3.3 MPa | 6.2 (hướng yếu nhất) |
| Cẳng | độ võng ngang ở bàn chân, lực bên 12 N | **2.4 mm** [ước tính] | — |

Kết luận: chỗ yếu nhất là **ép mặt nhựa quanh insert chốt dưới** (SF 2.9 khi kẹt servo) → dùng insert dài 6 mm có gờ, hoặc ống lót đồng Ø6 ép vào cẳng. Độ võng ngang cẳng tương đương v2.2 (cẳng 12 mm đặc thay ống 14 mm rỗng) — in ≥ 4 vách, infill ≥ 40 %.

## 4. Va chạm

| Phép kiểm | Số tư thế | Kết quả | Công cụ |
|---|---|---|---|
| Chồng lấn toàn lắp ráp ở tư thế đứng (Fusion) | 1 | **0** (trừ cặp vỏ–bích cùng 1 servo, mô hình hoá có chủ ý) | Fusion analyzeInterference |
| A. Tư thế đứng, mọi cặp link | 1 | 0 | `check_collisions.py` (mesh v2.3 + MuJoCo) |
| B. Lưới từng chân (abad 5 × hip 9 × knee 5) | 900 | **0**; khe thân–chân nhỏ nhất **3.2 mm trước / 3.0 mm sau** (v2.2: 1.5 / 1.7) | 〃 |
| C. Chân trước × chân sau cùng bên | 288 | 14 (giống v2.2, cẳng–cẳng; cần quy tắc phối hợp chân trong firmware) | 〃 |
| D. Trot nền 0.10 / 0.15 m/s | 80 | 0 | 〃 |
| E. Trot + lệnh ngang/xoay + nhiễu ±30 mm | 400 | 0 | 〃 |
| Cơ cấu gối: tay quay, thanh, chốt × đùi, cẳng, đệm, giá vai; gối 0.35…2.60 × hông −1.6…1.6 | 46 × 17 | **0 chạm**; khe nhỏ nhất: thanh–tay quay 0.5 mm (có đệm 0.5), đai ốc chốt–đùi 0.6 mm, chốt–đùi 0.7 mm, thanh–cẳng 1.5 mm, tay quay–giá vai 18.8 mm | `check_knee_linkage.py` |

`--limits`: abad vào trong chân trước có thể tới 0.09 rad (v2.2: 0.06) — **giữ 0.06** (D-050).
Hạn chế: va chạm trong MJCF **không** mô hình tay quay/thanh đẩy (D-051); chúng nằm ngoài mặt đùi 2.5–8 mm — với phép C (cẳng chân trước chạm đùi chân sau) khe thực nhỏ hơn mô phỏng tối đa 5 mm.

## 5. Không gian lắp điện tử (D-047)

| Cụm | Kích thước (nguồn) | Vị trí (hệ thân, mm) | Khe/ghi chú |
|---|---|---|---|
| ESP32-S3-DevKitC-1 trên tấm PCB đục lỗ 70 × 30 + 2 header cái 2×22 | PCB 62.74 × 25.4 (bản vẽ PCB Espressif); module WROOM-1 18 × 25.5 × 3.1 [datasheet, cần đối chiếu] | x −40.5…29.5, y 11…41, z −6…8.9 | 4 cột M2.5 cũ; cổng USB quay về −x (đuôi) |
| PCA9685 Adafruit #815 | 62.5 × 25.4 × 3 mm; 9 g có header (trang Adafruit) | x −40…22.5, y −42…−16.6 | header servo quay cạnh −y; cầu đấu V+ **không dùng** (E1) |
| LM2596 5 V | 43 × 21, cao ~14 [mô tả shop, cần đo] | x −40…3, y −12…9, z −11…2.6 | |
| GY-521 (MPU6050) | 16 × 21 [ước tính] | x 8…24, y ±10.5 | gần tâm thân (site IMU MJCF x 16 mm) |
| SZBK07 20 A | ~60 × 54.2 × 28 (mô tả shop) | x ±30, y ±27.1, z 13.5…41.5 | **lõm 1.5 mm** sàn trên; khe nắp 0.5 mm ⚠️ đo module thật |
| INA219 | giữ v2.2 25.5 × 22.3 | x −36…−10.5, y 28…50.3 | dời +1 mm để không chạm buck |

Chồng lấn toàn lắp ráp = 0 sau khi sửa 2 chỗ (header INA219 chạm MOSFET, IC LM2596 chạm cuộn cảm).

## 6. Đi dây
- Dây servo gối giờ ra ở **khe sau-trên hộp servo** (x −18…−9, z −30…−14), sát trục hông → đường tới vai ngắn hơn v2.2 (trước phải đi từ gối lên), không còn dây đi qua khớp gối. **[chưa kiểm bằng ống Ø2.5 trong Fusion cho v2.3]** — khi lắp: chừa vòng dây ~30 mm quanh trục hông.
- Dây servo DS3225 dài ~30 cm [nhà bán] đủ tới PCA9685 (đường thẳng < 20 cm).

## 7. Lắp ráp, bảo trì (chân)
1. Ép 2 ổ 625ZZ vào lỗ Ø16 ở 2 nửa đùi (nóng nhẹ nếu chặt).
2. Đặt servo gối vào nửa trong (bích kẹp giữa 2 nửa như v2.2), luồn dây qua khe sau-trên; ghép nửa ngoài.
3. **Hiệu chuẩn servo gối trước khi lắp horn** (E6): đặt servo ở góc trung tâm, lắp horn tròn + tay quay ở góc θ tương ứng gối đứng (1.31 rad).
4. Cẳng: ép insert M3 lỗ chốt; xỏ trục ISO 7379 Ø5 từ phía trong đùi qua 2 ổ → ống đệm → cẳng → siết vào insert/đai ốc M4.
5. Lắp thanh đẩy: chốt vai Ø4 trên (đai ốc mỏng M3 phía trong), chốt vai Ø4 dưới vặn vào insert cẳng; đệm 0.5 mm giữa tay quay và thanh.
- Thay servo gối: tháo nửa ngoài đùi (không cần tháo cẳng nếu tháo chốt trên thanh). Thay đệm chân: 1 bu lông M3.

## 8. Mười hai câu hỏi cho các chi tiết mới/đổi

Cột: 1 chức năng · 2 vì sao cần · 3 kích thước · 4 đủ chịu lực · 5 vật liệu · 6 giảm khối lượng · 7 bỏ được không · 8 thay tiêu chuẩn · 9 CNC/laser · 10 in 3D · 11 lắp/tháo · 12 va chạm.

| Chi tiết | 1–2 | 3–4 | 5–6 | 7–8 | 9–10 | 11–12 |
|---|---|---|---|---|---|---|
| femur_v23_inner (nửa đùi trong) | khung đùi, ôm servo gối, moay-ơ hông, ổ bi gối trong | bao 33.7 × 31.5 × 148.5 (u 22.5–54); uốn SF 22 | PETG 68.2 g; có thể khoét lõi thân dưới (−5 g) nhưng in infill đã tương đương | không bỏ; không có chuẩn | CNC được (khối đặc) nhưng đắt; **in 3D** nằm, mặt tách xuống | bắt 2 nửa bằng vít M3 + insert; khe thân ≥ 3.0 mm |
| femur_v23_outer (nửa đùi ngoài) | nắp servo, ổ bi gối ngoài | dày 10 mm; tải nhỏ | PETG 25.6 g | không bỏ (giữ bích servo) | in 3D | tháo để thay servo; thanh đẩy cách 2.5 mm |
| calf_v23 (cẳng) | nối gối–bàn chân, tay đòn nhận thanh đẩy | 24.6 × 12 × 141.5; uốn ngang SF 6.2, võng 2.4 mm | PETG 24.7 g | không | in 3D (nằm, 4 vách) | 1 trục + 1 chốt; khe thanh 1.5 mm |
| foot_pad_TPU_R15 | tiếp đất, giảm chấn, ma sát | cầu R15 + cổ R9 | TPU 95A 8.4 g | không | in TPU 20–25 mm/s | 1 bu lông M3×20 chìm |
| knee_crank_Al_r22 (tay quay) | truyền mô-men servo → thanh | r 22, dày 2.5, rộng 8; SF 4.1 | Al 6061 2.8 g | không | **cắt laser/CNC** tấm 2.5 mm; in PETG **không** khuyến nghị (SF < 1.5) | 2 vít M3 lên horn tròn 25T |
| knee_link_rod_Al (thanh đẩy) | nối tay quay – tay đòn cẳng | 62 mm tâm lỗ, 6 × 2.5, đầu R4; SF 5.5 (ổn định) | Al 6061 2.7 g | không | cắt laser/CNC; khoan lỗ 4.1 H8 | 2 chốt vai; khe 0.5–2.5 mm |
| chốt ISO 7379 Ø4-M3 (×2) | khớp quay thanh đẩy | SF 5.3 (uốn) | thép 8.8 / inox | — | **tiêu chuẩn** | đai ốc mỏng DIN 439 / insert |
| trục gối ISO 7379 Ø5 × 45 | trục quay gối trong 2 ổ | tải ổ SF 4.6 | thép 9.4 g; ống thép rỗng Ø5/3 giảm ~4 g [chưa kiểm cứng] | — | tiêu chuẩn | xỏ từ phía trong đùi |
| 2 ổ 625ZZ gối | đỡ trục gối | 5 × 16 × 5 | thép | — | tiêu chuẩn | ép vào đùi |
| ống đệm 8/5.1 × 6.5 | giữ khe đùi–cẳng, kẹp vòng trong | — | thép/đồng | — | tiêu chuẩn (cắt ống) | — |
| Tấm PCB đục lỗ 70 × 30 + header cái | đỡ ESP32 DevKitC-1 (không lỗ vít), đi dây I2C | — | 8.5 g [ước tính] | có thể thay bằng PCB tự làm sau | tiêu chuẩn | rút ESP32 ra để nạp lại |
| Lõm 1.5 mm sàn trên | chỗ cho chân linh kiện dưới PCB buck | còn đáy 1.5 mm | PETG −5.8 g | bỏ nếu buck thật thấp hơn 26.5 mm | in | — |

## 9. Hạn chế, chưa kiểm
- Tải servo khi đi (mechanics_check), độ bền lát cắt cho vai/keel ở v2.3, mỏi: **chưa chạy lại** (Ubuntu).
- Khung tên bản vẽ tự sinh; module điện tử có kích thước theo mô tả shop → đo lại khi mua.
- Document Fusion chưa lưu (theo quy tắc); file `cad/v2_3/TNQ12_v2_3.f3d` đã xuất.
- Độ rơ: 4 khớp quay của hình bình hành cộng thêm rơ so với v2.2 → cần lỗ H8 + bu lông vai, đo rơ ở bàn chân khi lắp thử.

## 10. Sửa sau rà soát độc lập (16/12, D-052, D-053) — **số ở mục này thay các số tương ứng phía trên**
Rà soát: `INDEPENDENT_REVIEW_v2_3.md` (cùng thư mục) (phiên kiểm tra độc lập, chạy lại mọi script, đo STL).

| ID | Phát hiện | Đã xử lý |
|---|---|---|
| R1 🔴 | tay quay không có chỗ bắt vào servo | horn đĩa 25T Ø25 + tay quay phẳng Al 2.5 (4 vít M3, r 9); giới hạn gối −2.20 rad (D-052) |
| R2 🔴 | chốt dưới chỉ ren M3 trong insert | bu lông vai Ø4 × 16 xuyên cẳng; uốn 110 MPa (SF 5.8) khi kẹt. ⚠️ ép mặt PETG lỗ chốt SF 1.1–1.4 → **ép ống lót đồng Ø6/4 × 12 (chưa vẽ)** |
| R3 🟠 | tải ổ ngoài tính sai (chia đôi) | tĩnh học dầm: ổ ngoài 310/390 N → đổi **635ZZ** (C0 ~1.06 kN [catalogue tham khảo]), SF 3.4/2.7 |
| R4 🟠 | không có ống đệm giữa 2 ổ | ống đệm 8/5.1 × 18, lỗ Ø9 trong đùi |
| R5 🟠 | "Ø4.1 H8" mâu thuẫn; rơ | CAD vẽ lỗ Ø4.1 (khe); **gia công: doa Ø4 H8, chốt vai Ø4 f7**, vai dài hơn chồng lớp 0.1 mm. Rơ 4 khớp ước 0.3–1.8° → đo khi lắp |
| R6 🟠 | servo 180° kéo được qua điểm chết θ = 0 | **giới hạn PWM servo gối trong firmware** ứng với β 0.35…2.20; hiệu chuẩn trước khi lắp tay quay (E6). Chưa có chặn cơ khí |
| R7 🟠 | chưa xét va đập | ghi nhận; thử rơi/đá khi có phần cứng |
| R8 🟠 | "2/3" chỉ đúng cho thân dưới | **nói rõ:** thân dưới 29 mm (= 2/3 của 44) dài ~47 mm (≈ 1/3 chiều dài đùi); hộp servo 40 mm (≈ 91 %); bề ngang cả cụm kể cả tay quay/chốt ~54 → ~50 mm. Lợi ích chính là khối lượng dồn về hông và dáng chân, không phải chân mỏng hẳn |
| R9 🟠 | "−44 %" chỉ là link đùi | quán tính **cả chân** quanh trục hông chỉ giảm ~10–15 % (cẳng nặng hơn) |
| R10 🟠 | uốn trục servo khi kẹt | 2.0 N·m (không phải 1.5) — vẫn là rủi ro, đo rơ servo gối |
| R12 🟡 | URDF không mô hình vòng kín, rơ | ghi trong báo cáo; DR trễ/nhiễu bù một phần |

Số cuối (sau sửa): đùi **196.9 g**, cẳng **48.4 g**, CAD 2 716 g, URDF **2.836 kg**; trọng tâm −12.9 mm → `stance_x_shift` −12.9 mm; tư thế đứng q = (0, 0.6977, −1.2142); mô-men gối đứng 0.44–0.46 N·m (≈ 19 % kẹt).
Va chạm (mesh v2.3 cuối): B 900 tư thế 0 vi phạm (khe 3.2/3.0 mm); **C chân trước–sau 24 tư thế < 1.5 mm** (v2.2: 14; đệm R15 to hơn) → quy tắc phối hợp chân trong firmware; D, E 0. Cơ cấu gối 0.35…2.20 rad: 0 chạm, khe nhỏ nhất 0.5 mm (thanh–tay quay, có đệm 0.5) trừ đai ốc mỏng chốt dưới tựa đầu vai (0.1 mm, có chủ ý).
Fusion: timeline 1682, 223 body, chồng lấn 0 ở tư thế đứng.

### 12 câu hỏi cho chi tiết thêm sau rà soát
| Chi tiết | Trả lời ngắn (1 chức năng · 3 kích thước · 4 bền · 5 vật liệu · 8 tiêu chuẩn · 9/10 gia công · 11 lắp · 12 va chạm) |
|---|---|
| horn đĩa 25T Ø25 × 3 | nối trục servo với tay quay · tiêu chuẩn (kèm servo/mua) · cắt 4 vít M3 SF > 27 · nhôm · **mua sẵn**, đo PCD lỗ · vít tâm M3 vào trục servo · khe thanh ≥ 0.7 mm ở β 2.20 |
| tay quay phẳng Al 2.5 | truyền mô-men · r 22, moay-ơ R12.5 · uốn SF 4.1 · Al 6061 · **cắt laser** tấm 2.5 · 4 vít M3 lên horn · cách đùi 5.5 mm |
| bu lông vai Ø4 × 16 xuyên cẳng | khớp thanh–cẳng · SF 5.8 (uốn) · thép 8.8 · tiêu chuẩn ISO 7379 · đầu ngoài cẳng, đai ốc mỏng trong · cần ống lót đồng |
| ổ 635ZZ (ngoài) + 625ZZ (trong) + ống đệm 18 | đỡ trục gối · SF 2.7–8.3 [C0 tham khảo] · tiêu chuẩn · ép vào 2 nửa đùi, ống đệm kẹp vòng trong |

## 11. Cập nhật 16/12 chiều — bàn chân (D-054), vật liệu khi xuất (D-055)
- Đệm cầu R15 → bàn chân ủng TPU `foot_paw_TPU_dog` (11.0 g), bu lông M3×18 + nylock; chi tiết, kiểm in và độ bám: `BODY_SPACE_POSTURES_v2_3.md` mục 5.
- Khối lượng cẳng 48.4 → 51.2 g; URDF 2.848 kg. Các con số khối lượng ở mục trên của file này là trước D-054.
- D-055: luôn xuất bằng `cad/tools/export_v2_3_fusion.py` (áp `cad/v2_3/material_map.json`).
