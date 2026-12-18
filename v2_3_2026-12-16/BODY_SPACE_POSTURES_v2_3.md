# Không gian thân, thay linh kiện, tư thế đặc biệt, khả năng chế tạo — TNQ-12 v2.3 (16/12/2026, cập nhật D-057 17:30)

Nguồn số: `cad/v2_3/step_links/base.step` (hộp bao từng solid, đo bằng build123d), `models/meshes_v2_3/*.stl`,
`scripts/check_postures.py` → `results/postures_v2_3.json`. Kích thước linh kiện ngoài: trang nhà sản xuất/shop (ghi nguồn ở cuối).
Ký hiệu: **[đo CAD]** · **[tính]** · **[nguồn ngoài]** · **[ước tính]**.

## 1. Khoang thân sau D-057 (16/12 17:30) [đo CAD]
Ảnh: `cad/v2_3/images/TNQ12_v2_3_battery_bay_v24_{iso,side}.png`, `TNQ12_v2_3_top.png`.
- Vỏ thân (chassis_tub): ngoài **176 × 114 × 92 mm** (trước 84: đáy hạ 8 mm), vách 3 mm (trong ±54), **đáy trong z −46**, nắp z 42…44.4.
- Khoang giữa 2 vách ngăn (x ±65.5): 131 × 108 × 88 mm ≈ 1.25 L; 4 servo abad ở 4 góc (|x| 49.5–85.5, |y| 33–53, z −30…10).
- 3 tầng: **khoang pin** z −46…−15 · **tầng dưới** z −11…12 (ESP32-S3, PCA9685, LM2596, IMU, tụ, cút nối) · **tầng trên** z 13.5…41.5 (buck SZBK07, INA219, MOSFET).
- **Khoang pin = 170 × 54 × 30.5 mm** (x ±85, |y| ≤ 27, z −45.9…−15.4), xuyên qua cửa sổ của 2 gân ngang và 2 vách ngăn; kiểm bằng phép giao hộp với mọi chi tiết thân: 0 chồng lấn [CAD]. Trước D-057: 130 × 62 × 23.
- Cầu chì 25 A dời lên z −2…35 (phía sau, sát vách đuôi) để không chắn đầu khoang pin.
- **Đường đi dây** [CAD]: 2 giếng đứng ở x ±(48…65), |y| < 33 (giữa sàn dưới và servo abad) nối khoang pin ↔ tầng dưới ↔ tầng trên; dây pin ra đuôi (XT60, công tắc, cổng balance) qua giếng sau.
- **Lỗ bắt tải trên nắp:** 34 lỗ Ø3.4 lưới 20 mm (x −80…80, y −40…40, bỏ những chỗ dưới nắp có linh kiện cao). Mỗi lỗ có ≥ 4.5 mm trống phía dưới cho đai ốc M3 [CAD].

## 2. Thay linh kiện sau này — có đủ chỗ không? [CAD + nguồn ngoài]

| Kịch bản | Kích thước | Kết luận sau D-057 | Ghi chú |
|---|---|---|---|
| Pin hiện tại LiPo 2S 3000 | 130 × 44 × 22 (khối giữ chỗ 175 g) | ✅, còn dư dài 40, rộng 10, cao 8.5 mm | dư dài dùng cho dây ra XT60 + mút xốp |
| LiPo 2S 5000 "dài" (Gens Ace 139 × 47 × 25.5; Zippy 137 × 46 × 26; Turnigy 135 × 44 × 18) | ≤ 139 × 47 × 26 | ✅ (đã thử hộp 139 × 47 × 26: 0 chồng lấn) | dư ≥ 31 mm dài cho dây, 7 mm rộng, 4.5 mm cao cho mút đệm |
| LiPo 3S 2200 | ~106 × 34 × 24 | ✅ | đổi 2S → 3S: kiểm đầu vào SZBK07, ngưỡng cắt áp INA219/firmware, cầu chì, sạc; ghi DECISION_LOG |
| Pin lớn hơn | > 165 × 52 × 29 | ❌ | 3S 5000 (~140 × 46 × 36) quá cao |
| Raspberry Pi 5 / Jetson Orin Nano Dev Kit (100 × 79 × 21, cấp 19 V) | — | ❌ không đặt trong thân (tầng trên đã có buck 60 × 54) | **bắt trên nắp** qua lưới lỗ M3: in một tấm đế/hộp riêng; Jetson cần nguồn 19 V riêng từ pin |
| Camera / LiDAR nhỏ | — | đầu đã có camera + 2 HC-SR04 | LiDAR bắt trên nắp |

**Quy tắc khoảng dư (áp dụng khi đổi linh kiện):** ≥ 3 mm quanh pin (mút xốp chống rung), ≥ 25 mm ở đầu pin có dây, ≥ 5 mm quanh module có cổng cắm, không để dây đè lên tản nhiệt SZBK07. Tải gắn trên nắp **≤ 0.3–0.5 kg** [ước tính] cho tới khi Code chạy `mechanics_check` với tải thật.

## 3. Các tư thế đặc biệt [tính — `scripts/check_postures.py`, mesh v2.3 có bàn chân D-054, giới hạn gối −2.20; chạy lại 16/12 chiều]

| Tư thế | Góc (abad, hip, knee) | Tự va chạm | Tựa đất | Khe đáy thân – đất |
|---|---|---|---|---|
| Đứng (huấn luyện) | 0, 0.698, −1.214 | không | 4 bàn chân | 158 mm (gốc thân cao 220) |
| Đứng cao nhất (gối −0.35) | 0, 0.175, −0.35 | không | 4 bàn chân | 200 mm (gốc thân 261) |
| Đứng choãi (abad ra 0.40) | ±0.40, 0.698, −1.214 | không | 4 bàn chân | 115 mm |
| **Ngồi hết cỡ** (sau gập hết, trước duỗi) | trước 0, 0, −0.35; sau 0, 1.60, −2.20 | không | 4 cẳng/bàn chân, thân chúi −23.3° | 61 mm |
| **Nằm** (gập hết 4 chân) | trước 0, −0.20, −2.20; sau 0, 1.60, −2.20 | không | tựa trên cẳng/gối, thân **không** chạm đất | 58 mm |
| Bước dài nhất | trước −1.20 / sau 1.60, gối −0.35 | không | 2 chân phải (chân trái nhấc) | 195 mm |

- Với giới hạn gối mới −2.20 (D-052) robot **không nằm bẹp bụng** được: khi nằm tựa trên gối/cẳng, thân cách đất 65 mm. Muốn nằm bụng → đổi horn nhỏ hơn để mở lại −2.6 (chưa làm).
- Mọi tư thế trên nằm trong hành trình cơ cấu thanh đẩy (0.35…2.20 rad) → không chạm (xem `results/knee_linkage_v2_3.json`).
- Hạn chế: kiểm tĩnh học hình học, chưa xét động lực học khi chuyển tư thế (đứng dậy từ nằm cần mô-men lớn — Code kiểm trên Ubuntu).

## 4. Khả năng chế tạo từng chi tiết (in 3D / CNC / mua)

| Chi tiết | Cách làm | Kiểm | Cần chú ý |
|---|---|---|---|
| Nửa đùi trong/ngoài (PETG) | in, **mặt tách u 22.5 úp xuống bàn** | mọi lỗ (ổ bi Ø16/Ø19, trục, hốc servo) **thẳng đứng** khi in → không cần support | vách hộp servo phía trong mỏng nhất **1.8 mm** (≥ 4 đường 0.4) → nên tăng lên 2.4 nếu in hỏng; lỗ ổ bi in nhỏ ~0.1–0.2 mm → in thử 1 lỗ, doa |
| Cẳng (PETG 12 mm) | in nằm (u thẳng đứng) | lỗ trục Ø5.1, lỗ chốt Ø4.1 thẳng đứng | ép **ống lót đồng Ø6/4 × 12** ở lỗ chốt (SF ép mặt nhựa thấp); ≥ 4 vách, infill ≥ 40 % |
| Đệm chân TPU | in TPU 85A–95A, chậm | hình cầu hiện tại phải in có support | **đang thiết kế lại thành bàn chân đế phẳng có rãnh** (mục 5) → in đế úp bàn, không support |
| Tay quay, thanh đẩy (Al) | cắt laser/CNC tấm | phẳng 2D ✅ | tấm **2.5 mm** ít phổ biến → hỏi nơi cắt; nếu chỉ có 2 hoặc 3 mm: 3 mm vẫn vừa (khe thanh–đùi 2.5 → 2.0 mm) |
| Bu lông vai | mua | ISO 7379 Ø4: vai **6** (tay quay; thêm 2 vòng đệm 0.5) và **16** (cẳng) là chiều dài tiêu chuẩn; trục gối Ø5 × 45 — kiểm có bán, nếu không dùng × 50 + vòng đệm | không dùng vai 5.6 (không chuẩn) |
| Horn đĩa 25T | mua (thường kèm servo) | **đo vòng lỗ thật** trước khi cắt tay quay (CAD giả định 4 lỗ r 9) | |
| Ổ 635ZZ / 625ZZ | mua | — | |
| Thân, vai, sàn, nắp (PETG) | in | như v2.2 (`CAD_AUDIT_v2_2.md`) | lõm 1.5 mm sàn trên dưới buck |

## 5. Bàn chân (yêu cầu 16/12 chiều: "hình cầu nhìn buồn cười, muốn bám hơn") — ĐÃ VẼ (D-054)
Ảnh: `cad/v2_3/images/TNQ12_v2_3_detail_foot_pad_FL{,_bottom,_side}.png`; script: `cad/tools/v23_foot_paw.py`; STL in: `cad/v2_3/stl_print/*_calf__foot_paw_TPU_dog.stl`.

**Hình dạng** [CAD]: "ủng" TPU ôm đầu cẳng — cổ nón cụt R10 → R15, thân dẹt kéo dài về phía mũi (bán trục 18 × 17 × 11 mm), mặt dưới là **đế lăn R25**; bao 34 × 34 × 38 mm, 16.9 cm³, **11.0 g** (TPU 50 % infill, ước tính 650 kg/m³). Mặt đế có 1 rãnh ngang (2 × 4 mm) chia gót/ngón, 2 rãnh dọc (1.6 × 4 mm) chia 3 đệm ngón, 2 vi rãnh ở gót.

**Vì sao vẫn giữ mặt đế cong (không làm đế phẳng)** [kiến thức chung, chưa tra lại]: robot 4 chân thương mại (Unitree, ANYmal, Spot) đều dùng bàn chân cao su tròn: chân chạm đất ở nhiều góc cẳng khác nhau, đế phẳng sẽ chạm bằng mép khi cẳng nghiêng → điểm tựa nhảy, dễ trượt và sai lệch với mô phỏng. Đế lăn R25 (cong ít hơn cầu R15) cho vùng tiếp xúc rộng hơn khi TPU lún mà vẫn lăn êm.

**Khớp với mô phỏng** [tính]: tâm đế lăn đặt sao cho ở tư thế đứng điểm chạm đất **trùng** cầu R15 cũ (hệ cẳng (−7.41, 0, −143.04) mm) → `foot_radius` 0.015, IK, chiều cao đứng **không đổi**; MuJoCo/Isaac vẫn dùng cầu R15. Sai lệch khi cẳng nghiêng Δ so với tư thế đứng: chiều cao tâm bàn chân 25 − 10·cos Δ − 15 = **0.45 mm ở Δ = ±0.3 rad**; điểm chạm dịch dọc 10·sin Δ ≈ **3.0 mm**. Nhỏ hơn sai số lắp ráp/độ lún TPU → giữ cầu R15, dải ma sát rộng trong domain randomization lo phần còn lại.

**Độ bám — nói thẳng** [suy luận]: trên sàn nhẵn (gạch, gỗ) ma sát do **vật liệu** quyết định, rãnh gần như không giúp; rãnh có ích trên thảm, cỏ, sàn bụi/ẩm (thoát nước, cắn vào sợi). Thứ tự nên thử: TPU 95A (dễ in) → TPU 85A (mềm, bám hơn, in chậm 15–20 mm/s, máy đùn trực tiếp) → đúc silicone/PU Shore A 60–70 trong khuôn in 3D. **Hệ số ma sát chưa đo** — `foot_friction` 0.9 trong config là ước tính; đo bằng mặt phẳng nghiêng (tan góc trượt) trên sàn thật rồi đặt dải DR quanh giá trị đo.

**Lắp & chế tạo** [CAD + tính trên STL]:
- Bắt bằng **1 bu lông ISO 4762 M3×18 + đai ốc nylock DIN 985 M3** xuyên lỗ Ø3.2 của cẳng tại z −123. Đầu bu lông và đai ốc nằm trong hốc của ủng và **tựa thẳng lên mặt PETG** của cẳng (không kẹp qua TPU → không lỏng dần do TPU chảy). Ủng không xoay được vì lòng ủng ôm đúng hình đầu cẳng.
- Kiểm chồng lấn Fusion trong cẳng: **0** (4 chân).
- In: **úp miệng ủng xuống bàn**, đế cong hướng lên: mặt hẫng > 45° chỉ **3.5 %** diện tích (in ngược lại: 18 %); diện tích bám bàn 155 mm² → nên dùng brim 3–5 mm. 3 vách, 50 % gyroid.
- Thành mỏng nhất ~1 mm ở phía gót quanh mũi cẳng (diện tích < 16 mm²) — đủ cho TPU với vòi 0.4 (2 đường vách); không chịu lực chính.
- Hốc đai ốc Ø6.2 tròn, đai ốc M3 lục giác 5.5 mm (đo góc ~6.35 mm) → **ép vào TPU** giữ không xoay khi siết. Nếu in TPU 85A quá mềm, giữ đai ốc bằng cờ lê 5.5.

**Tư thế với bàn chân mới** [`check_postures.py`, mesh sau D-054]: đứng / đứng cao / đứng rộng: tựa 4 bàn chân, khe đáy thân 158 / 200 / 115 mm; ngồi hết cỡ: nghiêng −23.3°, khe đáy thân 61 mm; nằm: −2.3°, khe 58 mm (số sau D-057); bước dài: không lỗi. **0 tự va chạm** ở cả 6 tư thế. (Cách tìm điểm tựa đã sửa: bao lồi dưới + hình chiếu trọng tâm, thay cho quét góc bước 0.25° có thể bỏ sót.)

## 6. Đi tiến / lùi / trái / phải với bàn chân mới (yêu cầu 16/12 16:47) — kiểm HÌNH HỌC
Script `scripts/check_gait_directions.py` → `results/gait_directions_v2_3.json`. Dáng đi trot gốc (1.5 Hz, duty 0.6, nhấc 20 mm), 80 pha/chu kỳ, mesh có bàn chân ủng. **Vẫn 12 servo** (3/chân: abad, hông, gối — servo gối đặt trên đùi, kéo cẳng qua thanh đẩy; không thêm khớp).

| Lệnh | Lỗi IK / giới hạn khớp | Tự va chạm | Bàn chân thật − cầu R15 (chân chống) | Khe chân đá – đất (giữa pha đá) | Biên tĩnh pha 4 chân |
|---|---|---|---|---|---|
| Tiến 0.10 / 0.15 m/s | 0 / 0 | 0 | −0.05 / −0.12 mm | ≥ 9.9 mm | ≥ 96 mm |
| Lùi 0.10 / 0.15 m/s | 0 / 0 | 0 | −0.05 / −0.13 mm | ≥ 9.9 mm | ≥ 95 mm |
| Trái / phải 0.05 m/s | 0 | 0 | ≤ 0.01 mm | ≥ 10.0 mm | ≥ 102 mm |
| Trái / phải 0.10 m/s | **31/80 pha** | 0 | — | — | — |
| Quay ±0.5 rad/s | 0 | 0 | −0.05 mm | ≥ 9.9 mm | ≥ 92 mm |
| Chéo (0.10, ±0.05) | 0 | 0 | −0.09 mm | ≥ 9.9 mm | ≥ 98 mm |

Đọc kết quả:
- **Bàn chân mới không làm hỏng dáng đi theo hướng nào**: không chạm chân khác/thân, không quẹt đất khi đá, chỗ chạm đất lệch cầu mô phỏng ≤ 0.13 mm.
- **Đi ngang bị giới hạn |vy| ≤ 0.05 m/s** — không phải do bàn chân mà do giới hạn abad vào trong chân trước 0.06 rad (D-036, giữ khe thân–chân ≥ 1.5 mm). Nới lên 0.08 rad → |vy| ≤ 0.07 m/s (phải chạy lại `check_collisions` trước, D-050/D-056).
- Trọng tâm chỉ nằm trong đa giác chống **20 % chu kỳ** (pha 4 chân chạm); 80 % còn lại là pha 2 chân chéo — trot **ổn định động**, không ổn định tĩnh. Vì vậy câu "đi ổn định" **chưa trả lời được bằng hình học**: phải mô phỏng động lực học (ngã/không, nghiêng thân, bão hoà mô-men servo) trên Ubuntu — đã giao Code (HOP_THU 16/12 chiều). Policy hiện có chỉ học **tiến 0…0.15 m/s**; lùi/ngang/quay cần huấn luyện thêm (đề xuất D-056).
- Muốn ổn định tĩnh hoàn toàn (ví dụ đi chậm mang tải) thì dùng dáng **crawl** (1 chân nhấc mỗi lúc) — chậm hơn, chưa có trong code.

## Nguồn ngoài
- Jetson Orin Nano Developer Kit 100 × 79 × 21 mm: NVIDIA developer blog / SparkFun DEV-22098; nguồn 19 V: Seeed (Mouser).
- LiPo 2S 5000: Turnigy 135 × 44 × 18 (HobbyKing), Gens Ace 139 × 47 × 25.5 (AMain), Zippy 137 × 46 × 26 (HobbyKing), shorty 95.5–96 × 46–47 × 19–25 (Newegg, HobbyEtc).
- Raspberry Pi 5: 85 × 56 mm (tài liệu Raspberry Pi).
