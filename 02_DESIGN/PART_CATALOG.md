> **Cập nhật 10/12/2026:** bảng này viết cho CAD v2. Bản rà soát mới nhất (CAD v2.2, 12 câu hỏi cho từng chi tiết, khối lượng mới) ở `02_DESIGN/DESIGN_REVIEW_v2_2.md`; thay đổi v2 → v2.1 ở `CAD_AUDIT_v2_1.md`, v2.1 → v2.2 ở `CAD_AUDIT_v2_2.md`.

# Danh mục chi tiết TNQ-12 v2 — mỗi chi tiết: để làm gì, kích thước, vật liệu, chế tạo, liên kết, đã tối ưu gì

Hệ toạ độ: mỗi component Fusion = 1 link URDF, **gốc tại tâm khớp**, X trước, Y trái, Z lên (kích thước ghi cho chân FL; chân khác lật gương). Khối lượng: Fusion tính từ vật liệu đã gán (PETG FDM 1150 kg/m³ cho chi tiết thành mỏng, 850 kg/m³ cho khối dày — ước tính, **cân lại sau khi in**).
Trạng thái: ✅ đã kiểm hình học (va chạm 12 tư thế = 0) · ⚠️ phụ thuộc kích thước servo/horn chưa đo.

## A. Thân (link `base`) — 1.056 kg (CAD) + 0.12 kg dây/vít

| Chi tiết | Để làm gì | Kích thước chính (mm) | Vật liệu / chế tạo | Liên kết, tháo lắp | Tối ưu đã làm |
|---|---|---|---|---|---|
| `chassis_tub` | khung chịu lực chính, giữ 4 servo abad, chứa điện tử | 176 × 114 × 84, thành 3, đáy 4, R10 góc đứng | PETG, FDM, in đứng đáy xuống, không cần support | bắt nắp bằng vít M3 + insert; cửa sổ đầu servo abad 21×41 | 4 cửa sổ đáy + 6 khe thành (giảm nhẹ + thoát nhiệt): 229 → ~175 g |
| `bulkhead_F/R` | vách đỡ tai servo abad (servo chịu mô-men abad truyền vào thân qua 4 vít) | 3 × 108 × 60, lỗ thân servo 20.6 × 40.6 | PETG, FDM nằm phẳng | 4 lỗ M3 Ø3.2/servo ⚠️; trượt vào tub | — |
| `bearing_bracket_F/R` | đỡ chốt Ø5 của ổ bi trước vai (gia cố trục abad 2 phía — ý tưởng mike4192/Kubina) | 6 × 104 × 72, R8 | PETG, FDM | bắt vào nắp/tub; chốt thép Ø5 ép | cửa sổ 52 × 50 (giữ vành quanh chốt) |
| `bearing_pin_5mm` ×4 | trục cho ổ 625ZZ phía trước vai | Ø5 × 6 | thép, mua sẵn (hoặc cắt từ trục Ø5) | ép vào bracket | — |
| `top_cover_front/rear` | che, chống bụi, mặt thẩm mỹ; khe thoát nhiệt trên buck 20 A | 2 nửa 152 × 116 × 2.4 (vừa bàn in ≥ 160 mm) | PETG trắng, FDM | 4–6 vít M3/nửa; mở để bảo trì điện tử | 4 → 2.4 mm (không chịu lực): −63 g; 6 khe 3 × 36 |
| `head` | gắn camera + HC-SR04 (khoảng cách 26 mm giữa 2 đầu dò — đúng module) | 21 × 64 × 60, vỏ rỗng 3 mm | PETG, FDM | vít vào bearing_bracket_F | rỗng ruột |
| `tail` | che đuôi, đầu nối sạc/công tắc | 17 × 48 × 52, rỗng | PETG, FDM | vít | rỗng ruột |
| `battery_holder_F/R` + khe dây đai | giữ pin không trượt khi robot ngã | 4 × 52 × 25, ôm pin 44.4 × 22.2 | PETG, FDM | dây đai velcro 20 mm | — |
| `deck_lower/upper` | 2 tầng đặt mạch (dưới: ESP32-S3, PCA9685, LM2596, IMU; trên: buck 20 A) | 96 × 100 × 3 | PETG, FDM | standoff 5 mm, vít M2.5 | — |
| `standoff_M2_5_h5` ×8 | nâng mạch cách tầng 5 mm (đi dây dưới mạch, tránh chập) | Ø5 × 5 | PETG hoặc trụ đồng M2.5 mua sẵn | ⚠️ vị trí lỗ mạch phải đo theo module thật | — |
| Module (pin, ESP32-S3, PCA9685, LM2596, MPU6050, SZBK07, camera, HC-SR04) | khối lượng thật cho mô phỏng | kích thước bao | vật liệu "khối lượng" (pin 175 g, buck 95 g…) | — | ⚠️ khối lượng module là ước tính — cân lại |
| 4 × servo abad | khớp abad | DS3225-class | mua | tai bắt vách, horn đĩa vào vai | — |

## B. Vai (link `XX_shoulder`) — 136.7 g/cái

| Chi tiết | Để làm gì | Kích thước | Vật liệu / chế tạo | Liên kết | Tối ưu |
|---|---|---|---|---|---|
| `abad_horn_25T` | nối trục servo abad → vai | Ø25 × 3 | nhôm 6061 (mua) | 4×M3 vòng Ø18 vào tấm sau ⚠️ + vít tâm M3 vào trục | lỗ luồn tua vít Ø7 |
| `shoulder_bracket` (1 khối in) | gồm: tấm sau (nhận horn abad), tấm trước (giữ ổ bi), giá kẹp servo hông (servo luồn qua lỗ 20.6 × 40.6, tai tựa mặt trên), 2 thanh giằng, **chạc đỡ ngoài khớp hông** | bao 44 × 98 × 70; tấm 6 mm; thành giá 5.7 mm | PETG (teal), FDM, in nằm mặt giá xuống, support ít | 4 insert M3 Ø4.0 cho tai servo hông; ổ 625ZZ ở tấm trước (trục abad) và ở chạc (trục hông) | gộp 5 khối rời thành 1 chi tiết in; rãnh đi dây 8 × 9 |
| `bearing_625ZZ` (trước) | đỡ trục abad phía đối diện horn → servo abad không chịu mô-men uốn | 5 × 16 × 5 | thép, mua | ép lỗ Ø16.1 | — |
| `bearing_625ZZ_hip_outer` | đỡ trục hông phía ngoài (quyết định D-008: tránh uốn ~0.7 N·m lên trục servo) | 5 × 16 × 5 | thép, mua | ép vào chạc | — |
| servo hông | khớp hip | DS3225-class | mua | 4 × M3 vào insert | — |

## C. Đùi (link `XX_thigh`) — 179.7 g/cái

| Chi tiết | Để làm gì | Kích thước | Vật liệu / chế tạo | Liên kết | Tối ưu |
|---|---|---|---|---|---|
| `hip_horn_25T` | nối trục servo hông → đùi | Ø25 × 3 | nhôm (mua) | 4 × M3 vòng Ø18 ⚠️ | — |
| `femur_half_inner` | nửa trong: moay-ơ hông (đầu tròn R15 đồng tâm trục hông — **chính là chi tiết tròn bạn hỏi**: để đầu đùi quay trọn quanh trục mà không quét vào giá vai, và làm mặt bắt horn dày 10 mm), ôm servo gối + rãnh tai | 28 × 31.5 × 157, R8 | PETG graphite, FDM, in mặt trong xuống | 4 insert M3 tai servo gối + 1 vít kẹp 2 nửa | **trước:** moay-ơ là khối rời đè lên vỏ (vẽ thừa) → **nay** gộp vào vỏ, khoét lõi (vành R11/R4.5), khoang rỗng thành 2.5 mm, khối gia cường quanh vít; rãnh luồn dây servo gối |
| `femur_half_outer` | nửa ngoài: kẹp servo gối, moay-ơ ngoài nhận chốt hông | 28 × 12.5 × 157 | PETG trắng, FDM | 4 vít M3 xuyên qua tai servo vào nửa trong | khoang rỗng; lỗ cho cổ trục servo |
| `hip_pin_5mm` | trục quay trong ổ chạc ngoài | Ø5 × 13 | thép | ép vào moay-ơ ngoài | — |
| servo gối | khớp knee (truyền động trực tiếp) | DS3225-class | mua | 4 vít M3 | — |

## D. Cẳng (link `XX_calf`) — 32.2 g/cái

| Chi tiết | Để làm gì | Kích thước | Vật liệu / chế tạo | Liên kết | Tối ưu |
|---|---|---|---|---|---|
| `knee_horn_25T` | nối trục servo gối → cẳng | Ø25 × 3 | nhôm (mua) | 4 × M3 ⚠️ | — |
| `calf_link` (1 khối in) | moay-ơ gối R14 + ống cẳng 2 đoạn (20×12 → 15×10) | dài 132 | PETG graphite, FDM in nằm | lỗ tua vít Ø7 xuyên moay-ơ | ống rỗng thành 2.4 mm; ứng suất uốn ≈ 2.2 MPa (lực ma sát 10 N × 130 mm) ≪ ~45 MPa |
| `foot_pad_TPU` | đệm bám sàn, giảm va đập; cầu R12 khớp MJCF | Ø24 × 20, bo R6 | TPU 95A, FDM 50% infill | ép/vít M3 vào đầu cẳng | — |

## E. Phương án CNC (khi cần cứng hơn)
Các chi tiết dạng tấm có thể gia công CNC nhôm 6061 dày 3 mm thay PETG: `bulkhead_F/R`, `bearing_bracket_F/R`, tấm trước/sau của vai. Các khối 3D (vỏ đùi, tub) giữ FDM vì CNC tốn kém và nặng hơn.

## F. Còn thiếu (trung thực)
- Lỗ vít bắt nắp–tub, bracket–tub, head–bracket chưa vẽ (vị trí đã dự kiến ở bảng trên).
- Kích thước lỗ tai/horn đang là giả định chuẩn ⚠️ — sửa sau khi đo servo.
- Bản vẽ 2D: cần làm trong Fusion Drawing (API Fusion không tạo bản vẽ 2D tự động được) — hướng dẫn ở `docs/03_fusion_cad.md`.
