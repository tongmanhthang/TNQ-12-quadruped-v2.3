# Rà soát kỹ thuật độc lập — CAD TNQ-12 v2.3 (16/12/2026)

Người rà soát: phiên kiểm tra độc lập (không tham gia thiết kế v2.3). Mục đích: tìm lỗi, số sai, khẳng định thiếu cơ sở trước khi chế tạo/huấn luyện lại.
Ký hiệu: **[đã kiểm]** = tôi tự tính hoặc chạy lại và có số · **[nhận định]** = đánh giá kỹ thuật, chưa có số đo/tính đầy đủ · **[chưa kiểm]**.
Mức độ: 🔴 phải sửa trước khi chế tạo/huấn luyện · 🟠 nên sửa · 🟡 ghi chú.

---

## 0. Kết luận ngắn

- Phần **động học hình bình hành đúng**: đo trực tiếp trên STL thì thanh 62.000 mm, tay quay 22.000 mm, tay đòn cẳng 22.000 mm, δ = 0.0958 rad, biên điểm chết 25.54°, lực 189/251 N đều khớp. Phép đổi quán tính (thứ tự Fusion, quy ước tensor, trục song song) cũng đúng: tôi dựng lại tensor từ mesh từng body và ra cùng kết quả.
- **Chưa nên đem đi chế tạo.** Còn 2 lỗi 🔴:
  - **R1.** Trong CAD **không có giao diện servo ↔ tay quay**: không có horn gối, tay quay chỉ có 1 lỗ. Horn đĩa Ø25 trong BOM, nếu lắp vào, sẽ **chạm thanh đẩy khi β > 2.27 rad**.
  - **R2.** **Chốt dưới (cắm vào cẳng) chưa được tính bền.** Tính lại thì chân ren M3 chịu uốn 389–517 MPa, ép mặt insert 30–39 MPa (SF ≈ 1.0 / 0.77). Script cho 7.9–10.5 MPa, tức thấp hơn thực tế khoảng 3.7 lần.
- Còn nhiều mục 🟠: tải ổ bi bị tính thấp khoảng 3 lần, không có ống đệm giữa 2 ổ, dung sai chốt mâu thuẫn ("Ø4.1 H8"), servo có thể kéo cơ cấu qua điểm chết, và hai con số trình bày cho Thắng bị phóng đại ("2/3 độ dày", "giảm 44 %").

## 1. Phạm vi và nguồn

Đã đọc: `02_DESIGN/CAD_AUDIT_v2_3.md` (đã chuyển sang `v2_3_2026-12-16/`), D-044…D-051 trong `DECISION_LOG.md`, `02_DESIGN/KINEMATICS.md` §1b, `02_DESIGN/ELECTRONICS.md` §8b, `robotdog/config.py`, `scripts/gen_model.py`, `scripts/check_knee_linkage.py`, `02_DESIGN/calc/linkage_strength_v2_3.py`, `scripts/convert_inertial.py`, `BOM.csv`, `cad/README.md`.
Dữ liệu: `cad/v2_3/{inertial_raw.json, body_manifest.json, body_counts.json, linkage_check_stl/*.stl}`, `models/meshes_v2_3/*.stl`, `models/inertial_cad_v2_{2,3}.json`, `cad/v2_2/body_manifest.json`, `models/tnq12.{urdf,xml}`, ảnh `cad/v2_3/images/TNQ12_v2_3_detail_knee_linkage_FL_iso.png`, bản vẽ `cad/v2_3/drawings/TNQ12_v2_3_ban_ve_chi_tiet.pdf`. Bản vẽ này xuất hiện trong lúc tôi đang rà soát (11:05–11:06), nên tôi chỉ đọc các trang TD-L03, L04, L06, L07.
Không đọc: STEP (máy không có OCC/gmsh). Không truy cập mạng.

Script kiểm của riêng tôi để ở `/tmp/rv/` (không đưa vào repo): `holes.py`, `hole3.py`, `thick.py`, `crank.py`, `sens.py`, `horn.py`, `inert.py`, `calc.py`, `linkC.py`.

## 2. Những gì đã chạy lại [đã kiểm]

| Lệnh | Kết quả | Khớp tài liệu? |
|---|---|---|
| `python3 scripts/gen_model.py` | "khối lượng URDF 2.772 kg (CAD 2.652 + 0.12), giới hạn 1.79 N.m" | ✓ |
| `python3 scripts/check_urdf.py` | 11/11 PASS; mục 7 in "URDF 2.776 kg, config 2.771 kg" | ✓ (2.776 = 2.772 + 4 link `foot` 1 g — 🟡 Y10) |
| `python3 -m pytest -q tests` | 5 passed (0.48 s) | ✓ — nhưng không có test nào cho cơ cấu gối (Y2) |
| `python3 scripts/check_knee_linkage.py` | biên 25.5°, sin θ min 0.431, lực 189 / 251 N; khe nhỏ nhất 0.50 (thanh–tay quay), 0.60 (đai ốc–đùi), 0.70 (chốt–đùi), 1.50 (thanh–cẳng), 18.82 (tay quay–giá vai) | ✓ số khớp CAD_AUDIT §2, §4 (xem Y2 về cách hiểu "0.5 mm") |
| `python3 02_DESIGN/calc/linkage_strength_v2_3.py` | đúng các số trong CAD_AUDIT §3 (25.8 MPa / SF 10.7; 251/1384 N; 120 MPa / SF 5.3; 66.9 MPa / SF 4.1; 10.5 MPa / SF 2.9; 146 N / SF 4.6; …) | ✓ số học đúng; **mô hình tải sai/thiếu** ở R2, R3 |
| `python3 scripts/check_collisions.py --out /tmp/rv/collision_rerun.csv` (~4 phút) | A 0; B 900/0, khe thân–chân FL/FR 3.2, RL/RR 3.0 mm; C 288/14; D 80/0; E 400/0 | ✓ trùng §4. Cho ra file /tmp để không ghi đè `results/` |

Ghi chú: theo yêu cầu, các lệnh trên đã ghi lại `models/*`, `results/knee_linkage_v2_3.json`, `results/strength_v2_3.json`. Các script này tất định, đầu vào không đổi.

## 3. Bảng phát hiện

### 🔴 Phải sửa trước khi chế tạo / huấn luyện

| ID | Phát hiện | Bằng chứng | Đề xuất |
|---|---|---|---|
| **R1** | **Giao diện servo gối ↔ tay quay không tồn tại trong CAD, và phương án horn trong BOM xung đột hình học.**<br>(a) v2.3 không có body horn gối. v2.2 có `knee_horn_25T` 3.98 g; v2.3 chỉ có `hip_horn_25T`.<br>(b) Tay quay chỉ có **1 lỗ Ø4.1**: không lỗ then hoa 25T, không lỗ vít tâm, không 2 lỗ M3 bắt horn. Khối bao 32.8 × 5.5 × 16.8 mm, tức là có moay-ơ dày 5.5 mm → **không thể "cắt laser tấm 2.5 mm"** như BOM/bản vẽ ghi.<br>(c) Đầu then hoa servo ở u 10–11.5, tay quay ở u 4.5–7. Horn đĩa "Ø25 × 3" (BOM dòng 2) phải nằm ở u ≈ 7–10, **trùng lớp thanh đẩy** (u 7.5–10). Khi β lớn, thanh đẩy chạy sát trục servo, cách mép 22 sin θ − 3 mm. | [đã kiểm] `body_manifest.json` (v2.2 vs v2.3); lát cắt STL tay quay ở u 5.75/8.5/9.9 (`/tmp/rv/holes.py`); bản vẽ TD-L06 trang 17 "Ø4.1 × 1"; `servo_knee_spline25T` tại x ±3, u 10–11.5, z −61…−55 (mesh đùi).<br>Quét FCL đĩa R12.5 dày 2.9 ở u 7.05–9.95 với thanh đẩy thật: **chạm từ β = 2.27 rad** (`/tmp/rv/horn.py`). Giải tích: R10 → 2.41; R11 → 2.36; R12.5 → 2.26 rad. | Đo horn thật rồi mô hình vào CAD. Chọn một trong ba: (a) dùng **horn tay đơn 25T** làm tay quay (khoan lỗ r 22); (b) moay-ơ kẹp 25T Ø ≤ 11 + tay quay bắt mặt đầu; (c) đổi thứ tự lớp. Sau đó chạy lại `check_knee_linkage.py` có horn. Nếu giữ đĩa Ø25 thì **hạ `KNEE` xuống ≈ −2.20** và huấn luyện lại. Bản vẽ tay quay: ghi phôi/công nghệ đúng (phay từ tấm ≥ 6 mm, hoặc tấm 2.5 mm + moay-ơ rời). |
| **R2** | **Chốt dưới (thanh ↔ cẳng) chưa được tính bền và là chỗ yếu nhất.**<br>Vai Ø4 của chốt chỉ nằm ở u 6–10, tức là ngoài cẳng. Bên trong cẳng (u 0–6) chỉ có **ren M3** trong insert Ø4 × 6. Lực thanh đặt ở u 8.75, nên cánh tay đòn tới mặt cẳng là **2.75 mm**.<br>Script chỉ tính chốt **trên** (công-xôn 3 mm trên vai Ø4). Với chốt dưới, script tính ép mặt F/(4·6) mà **bỏ qua mô-men**. | [đã kiểm] Lát cắt `pin_ISO7379_d4_M3_calf`: Ø3 ở u 0.5–5.5, Ø4 ở u 6.5–9.5, đầu Ø7 ở u 10.5–11.5. Lỗ cẳng Ø3.98–3.99 ở u 0.25…5.75 (`hole3.py`).<br>`calc.py`: M = 519 / 691 N·mm (189 / 251 N). Uốn chân ren M3 (d3 = 2.387) = **389 / 517 MPa**, so với 640 (8.8 theo giả định của script); CAD gán **"Stainless Steel"** (A2-70 chảy ~450 [nhận định]) → **SF 1.65/1.24 (8.8), ≈ 1.16/0.87 (inox)**.<br>Ép mặt insert khi kể cả mô-men (phân bố tuyến tính, D 4, L 6): **29.5 / 39.3 MPa** so với 30 MPa → SF 1.02 / 0.77. Script ghi 7.9 / 10.5.<br>Mỏi: ở τ gối 1.0–1.5 N·m (tư thế đứng θ 1.31) uốn danh nghĩa chân ren **97–145 MPa**, đảo chiều theo nhịp bước (đẩy/kéo), chưa nhân hệ số tập trung ứng suất ở chân ren. | Đưa vai chốt **vào trong cẳng**: bạc đồng có gờ ép vào cẳng, dài ≥ 8 mm, chốt xuyên, đai ốc khoá phía trong. Hoặc tối thiểu **nâng mặt cẳng quanh lỗ lên u 7.5** (ụ 1.5 mm) để cánh tay đòn còn ~1.25 mm. Chỉ định chốt **12.9**, không dùng inox. Thêm dòng tính chốt dưới (cả mô-men) vào `linkage_strength_v2_3.py`. |

### 🟠 Nên sửa

| ID | Phát hiện | Bằng chứng | Đề xuất |
|---|---|---|---|
| **R3** | **Tải ổ 625ZZ gối bị tính thấp khoảng 3 lần.** Script giả định 2 ổ chia đều (F + 40)/2. Thực tế cẳng nằm **công-xôn ngoài cả 2 ổ**: ổ ngoài ở tâm u 15, ổ trong u 39 (cách 24 mm), đường lực thanh ở u 8.75, lực đất ở u 0. | [đã kiểm] Vị trí ổ lấy từ mesh (u 12.5–17.5 và 36.5–41.5). `calc.py`: ổ ngoài = 1.26·F + 1.63·P_đất (+65 N do lực bên 12 N × 130 mm / 24 mm, cộng đại số nên bảo thủ) = **368 / 447 N** → SF theo C0r 670 = **1.8 / 1.5** (tài liệu ghi 5.9 / 4.6). Ổ trong chịu ngược chiều 74–90 N. Trục Ø5 tại ổ ngoài: M ≈ 2.4–2.7 N·m → **193–218 MPa**. | Sửa công thức trong script. Ghi rõ vật liệu trục: 12.9 (≥ 1000 MPa) thay vì "Stainless Steel" (inox thường chảy 200–450 MPa [nhận định]). Kiểm C0r theo catalogue thật. Cân nhắc đưa 2 ổ ra xa nhau hoặc đặt ổ ngoài sát cẳng hơn. |
| **R4** | **Không có ống đệm trong giữa 2 ổ gối** (khoảng u 17.5–36.5). Khi siết bu lông vai Ø5 thì: hoặc lực kẹp đi qua bi → vòng ngoài → vỏ PETG (dự tải dọc trục không kiểm soát, PETG bị rão), hoặc vòng trong không được kẹp và trục quay trượt trong lỗ ổ. Khe dọc trục phụ thuộc dung sai in ±0.2. | [đã kiểm] Danh sách body FL_calf/FL_thigh chỉ có `spacer_8x5.1x6.5_knee` (u 6–12.5); trục `knee_shaft_ISO7379_d5x45` chạy u −4…46.5. | Thêm ống 5/8 × 19 mm giữa 2 vòng trong (thép/đồng) và một đệm sóng hoặc đệm căn. |
| **R5** | **Dung sai chốt mâu thuẫn và rơ cơ cấu.**<br>"Lỗ Ø4.1 H8" (BOM dòng 25, bản vẽ TD-L06/L07, CAD_AUDIT §8) mâu thuẫn: Ø4.1 là lỗ thoát, còn Ø4 H8 là 4.000–4.018.<br>Chốt trên có vai 5.5 mm (u 4.5–10), đúng bằng chồng lớp 2.5 + 0.5 + 2.5. Siết đai ốc thì hoặc kẹp chết thanh, hoặc phải dùng vai dài hơn và chấp nhận rơ dọc.<br>Chốt dưới: thanh có **1.5 mm rơ dọc trục** (u 6–10 chứa thanh dày 2.5, không có đệm).<br>Nhôm làm mặt trượt cho chốt thép → lỗ mòn dần. | [đã kiểm] Lát cắt chốt/thanh (`holes.py`).<br>`sens.py`: tổng khe 0.1 / 0.2 / 0.3 mm dọc thanh → rơ gối **0.27 / 0.54 / 0.81°** ở tư thế đứng và **0.60 / 1.21 / 1.81°** ở biên. Bàn chân lệch **0.6–1.8 mm (đứng), 1.4–4.1 mm (biên)**, chưa cộng rơ hộp số servo. | Doa lỗ Ø4 H7/H8, hoặc ép bạc đồng có gờ. Vai chốt = chồng lớp + 0.1–0.2 mm. Thêm đệm căn ở chốt dưới. Đo rơ bàn chân khi lắp thử (đã có trong §9 CAD_AUDIT). |
| **R6** | **Servo đủ hành trình để đưa cơ cấu qua điểm chết θ = 0**, và không có chặn cơ khí. Horn lắp ở tâm servo ứng với θ = 1.31. Servo 180° quét được θ ∈ [−0.26, 2.88] rad, nên **vượt θ = 0** (ứng với β = −0.096, gối duỗi quá 5.5°). Khe cẳng–đùi 6.5 mm là khe giữa 2 lớp, không đổi theo góc, nên không có gì chặn cẳng. Ở điểm đổi nhánh, hình bình hành có thể lật sang tứ giác chéo: gối quay ngược chiều và kẹt hoặc gãy. Nếu dùng bản 270° thì cả 2 điểm chết đều tới được. | [đã kiểm] Số học θ; khe cẳng–đùi 6.50 mm như nhau ở β 0.35 và 0.65 (output `check_knee_linkage`).<br>[nhận định] Về hành vi đổi nhánh. | Thêm **chặn cứng** trên đùi/cẳng ở β ≈ 0.30 và ≈ 2.65. Kẹp độ rộng xung ngay ở tầng driver PCA9685, không chỉ trong IK. Giữ quy trình E6 (không lắp horn khi chưa hiệu chuẩn). Xác nhận servo là bản 180° hay 270°. |
| **R7** | **Không xét tải va đập / back-drive.** Mọi SF đều lấy τ ≤ mô-men kẹt 2.38 N·m. Khi bàn chân đập đất hoặc robot ngã, mô-men ngoài có thể vượt mô-men kẹt cho tới lúc hộp số trượt/gãy. Lực thanh tỉ lệ thuận: 2 × kẹt → ~500 N ở biên, lúc đó chốt dưới hỏng chắc chắn. | [nhận định] — chưa có số đo mô-men giữ của hộp số DS3225. | Tính lại ở ~2 × kẹt cho chốt, tay quay, ổ. Hoặc thiết kế chốt dưới thành "cầu chì" rẻ, dễ thay. Đo mô-men giữ servo trên bàn thử. |
| **R8** | **"Đùi còn 2/3" (D-044/D-045, gen_model) đúng về số học nhưng gây hiểu sai.**<br>Đoạn 29 mm chỉ có ở z −85…−132, khoảng **47/148.5 mm ≈ 32 % chiều dài đùi**. Hộp servo dày **40 mm (91 % của 44)** trên ~100 mm.<br>Nếu tính cả cơ cấu nằm ngoài mặt đùi: tại vùng servo, từ đầu chốt (u 2.7) tới mặt trong (u 52.5) là **49.8 mm**, so với 54 mm của v2.2 (gồm horn), tức chỉ giảm ~8 %. Đoạn dưới kể cả thanh đẩy: u 7.5…41.5 = **34 mm**. | [đã kiểm] Lát cắt ngang mesh đùi (`thick.py`): z 10…−80 dày 40–44 mm; z −90…−130 dày 29.0 mm; sâu 20.1–22.7 mm. | Khi báo cáo cho Thắng: ghi "thân dưới 29 mm (~1/3 chiều dài), hộp servo 40 mm, bề rộng tổng thể cả cơ cấu ~50 mm". |
| **R9** | **"Quán tính đùi quanh hông giảm 44 %" đúng cho riêng link đùi, nhưng servo hông quay cả chân.** Cẳng nặng thêm 10.7 g (trục thép + đệm R15). | [đã kiểm] Từ `inertial_cad_v2_{2,3}.json`, ghép cẳng qua góc gối (`/tmp/rv`, script inline).<br>Đùi: 1.440 → 0.810 ×10⁻³ kg·m² (−43.7 % ✓).<br>**Cả chân quanh trục hông**: tư thế đứng 2.353 → 1.991 (**−15.4 %**); chân duỗi 2.671 → 2.396 (−10.3 %); gập 2.60 rad: 1.762 → 1.231 (−30 %). | Sửa câu "chân vung nhẹ hơn" trong D-044 / CAD_AUDIT §1 thành "quán tính cả chân quanh hông giảm ~10–15 % trong dải dáng đi". |
| **R10** | **Uốn trục ra servo gối:** CAD_AUDIT §2 ghi "≤ F × ~8 mm = 1.5 N·m ở trường hợp xấu nhất", nhưng 1.5 là tính với F = 189 N. Với kẹt (251 N) thì **2.0 N·m**, lớn hơn cả 1.2 N·m p99 của v2.2 từng xếp 🔴 (D-038). Khi trot thì nhỏ hơn: ước 0.4–0.6 N·m với τ 1.0–1.5 N·m. Câu "giảm rủi ro D-038" có lý cho dáng đi, nhưng **chưa có số mô phỏng v2.3** (mechanics_check chưa chạy lại). | [đã kiểm] Số học. Cánh tay đòn 8 mm là [ước tính] (ổ servo ~u 15 so với u 8.75). | Chạy `mechanics_check` v2.3 (HOP_THU) để lấy p99 lực thanh, rồi dùng số đó để tính mỏi chốt, tay quay và trục servo. |
| **R11** | **Thiếu tệp so với tài liệu:** `cad/v2_3/TNQ12_v2_3.f3d` và `cad/v2_3/stl_print/` (CAD_AUDIT dòng 4 và 129, `cad/README.md` dòng 8–9) **không có** trong bản sao repo này. Bản vẽ PDF chỉ xuất hiện giữa lúc rà soát. | [đã kiểm] `find . -name "*.f3d"` → rỗng; `ls cad/v2_3`. | Kiểm trên máy Thắng. Nếu thiếu thật thì xuất lại trước khi cắt/in. |
| **R12** | **Mô phỏng (D-051): URDF không mô hình vòng kín.** Về mô-men/quán tính thì chấp nhận được (tỉ số 1, khối lượng thanh/tay quay ~7 g). Tuy vậy:<br>(a) rơ 0.3–1.8° (R5) + sai số chế tạo làm **tỉ số truyền 0.94–1.07** và lệch góc 1–3° **thay đổi theo góc**, không bù được bằng một offset;<br>(b) ma sát/giảm chấn khớp gối giữ nguyên v2.2 (damping 0.3, frictionloss 0.05), dù thêm 4 khớp quay + 2 ổ;<br>(c) nếu sửa R1 bằng horn đĩa thì `KNEE` phải đổi. | [đã kiểm] `sens.py`: thanh/khoảng S–K ±0.3 mm → lệch góc +0.78…+1.90° (dao động 1.1° trên hành trình); r ±0.2 mm → −1.1…+1.1°; tổ hợp L + 0.3 & r2 − 0.2 → −3.0…−0.6°, tỉ số 0.98–1.13. `gen_model.py` dòng 157/233. | Thêm vào DR: offset gối ±2°, vùng chết (backlash) ~1°, frictionloss gối 0.05–0.15. Sau khi lắp, đo đường cong β(θ_servo) và đưa vào firmware dưới dạng bảng tra nếu lệch > 1°. |

### 🟡 Ghi chú

| ID | Nội dung | Loại |
|---|---|---|
| Y1 | Khối lượng CAD thiếu horn gối (~4 g/chân), vít horn, insert, đệm 0.5 mm: ~+5 g/chân, ~+20 g toàn robot (nằm trong dư 0.12 kg nhưng nên ghi). D-051 và `convert_inertial.py` ghi cơ cấu "~6 g", CAD_AUDIT §1 ghi "7 g"; thực tế 2.78 + 2.72 + 1.21 + 0.24 = **6.95 g**. | [đã kiểm] |
| Y2 | "Khe thanh–tay quay 0.5 mm" là **khe dọc trục**, lấp bằng đệm 0.5 mm, nên thực tế là mặt trượt (khe 0). Khe trong mặt phẳng giữa moay-ơ R5.5 và thanh là 22 sin(2.696) − 3 − 5.5 = **0.99 mm** ở β 2.60. D-048 mô tả "R5.5 còn khe 0.5" chưa chính xác. Nhiều dòng "khe nhỏ nhất" của `check_knee_linkage.py` là khe lớp không đổi, nên cột "gối 0.35 rad" vô nghĩa. Script không có assert/exit code ≠ 0 khi chạm, và chưa có test pytest cho quan hệ β = θ − δ. Dòng `Rh @ … * 0 + Rh @ …` (dựng giá vai) thừa. Dấu góc hông bị đảo, nhưng lưới ±1.6 đối xứng nên kết quả không đổi. | [đã kiểm] |
| Y3 | Bu lông vai "ISO 7379 Ø4-M3" và "Ø5-M4": theo hiểu biết của tôi, dải kích thước chuẩn ISO 7379 bắt đầu từ cỡ lớn hơn; cỡ Ø4/M3, Ø5/M4 có trong catalogue hãng (Misumi, McMaster…), độ dài vai thường theo bước nguyên mm. Cần chốt mã hàng (độ dài vai, cấp bền) trước khi tính lại R2, R5. | [nhận định, chưa tra] |
| Y4 | Đai ốc mỏng DIN 439 trên chốt quay tự do có thể tự nới → dùng keo khoá hoặc đai ốc nylock. Khe đai ốc–đùi 0.6 mm, đầu chốt dưới–đùi 0.7 mm: sát nếu có rơ dọc trục và sai số in ±0.2. | [đã kiểm khe] / [nhận định] |
| Y5 | Góc truyền động ở biên chỉ 25.5° (thực hành thường muốn ≥ 40°). Trong dải dáng đi thực dùng (gối −1.76…−0.79, config.py) θ ∈ [0.89, 1.86], góc truyền ≥ 50.7° → ổn. | [đã kiểm] |
| Y6 | Tay quay rộng 8 mm (đo: 8.00 mm ở r 7–17). Nếu khoan 2 lỗ M3 PCD 18 cho horn thì mép còn 2.4 mm, có tập trung ứng suất. Với 6061-T6, mỏi ở mức kẹt là sát [nhận định]. | [đã kiểm bề rộng] |
| Y7 | Thanh đẩy: ứng suất kéo tại lỗ 25.8 MPa chưa nhân Kt tai chốt (~3) → ~77 MPa, vẫn SF ~3.5. Euler dùng trục yếu, như vậy là bảo thủ. | [đã kiểm] |
| Y8 | Đùi v2.3 chưa kiểm lại **xoắn** (lý do của D-028b) và chưa kiểm chỗ chuyển tiết diện 40 → 29 mm ở z ≈ −85. Vách trong hộp servo chỉ **2.0 mm** (servo u 14.5–50.5, mặt trong u 52.5). | [đã kiểm hình học] / [chưa kiểm bền] |
| Y9 | Cẳng: phép tính uốn ngang không trừ lỗ insert Ø4 × 6 (z −21.9) và lỗ trục Ø5.1, chưa nhân hệ số tập trung ứng suất. Ở hướng yếu nhất SF 6.2 nên vẫn đủ dư. | [nhận định] |
| Y10 | URDF 2.776 so với 2.772 kg: chênh 4 g do 4 link `foot` 1 g. Không ảnh hưởng. | [đã kiểm] |
| Y11 | Bản vẽ TD-L06/L07 ghi "khối lượng (mật độ FDM ước tính)" cho chi tiết nhôm (lỗi mẫu khung tên). BOM dòng 17 "insert dài 4–5.7 mm" khác ghi chú dòng 25 "insert dài 6 mm có gờ", mà lỗ cẳng sâu 6 mm. | [đã kiểm] |
| Y12 | Hiệu chuẩn: CAD vẽ ở β0 = 1.23 (θ 1.326), quy trình lắp §7 dùng θ 1.31 (tư thế đứng D-049). Chênh 0.9°, không sao, nhưng nên thống nhất một số. Bước then hoa 25T là 14.4°, nên offset lắp có thể lệch tới ±7.2°: nằm trong biên điểm chết 25.5°, firmware phải tính lại giới hạn xung sau khi hiệu chuẩn. | [đã kiểm] |

## 4. Khẳng định đã xác nhận đúng [đã kiểm]

**Hình học hình bình hành** (lát cắt STL, hệ component, mm):
- Lỗ thanh: (21.343, −63.336) và (21.343, −125.336) → **62.000**, Ø4.08.
- Lỗ tay quay so với trục servo (0, −58): **r = 22.000**, θ = 1.3255 rad → β0 = 1.2297 ✓ 1.23.
- Lỗ chốt cẳng tại **(2.104, −21.899)** hệ cẳng → r = 22.000, góc lệch 0.09579 ✓ δ 0.0958. Lỗ dưới của thanh khớp đúng θ = β0 + δ.
- Như vậy θ_k = θ_s và **β = θ_s − δ** ✓.

**Điểm chết và lực:**
- θ ∈ [0.4458, 2.6958]; biên **25.54°** mỗi phía; sin θ min **0.4312**.
- F = τ/(r sin θ) đúng: lực thanh song song SK, cánh tay đòn tới trục là r sin θ.
- **188.7 N** ở 1.79 N·m và **251.2 N** ở 2.383 N·m. Khi đứng: 0.44 N·m → **20.7 N**.

**Quán tính:**
- `convert_inertial.py` đúng thứ tự xx, yy, zz, xy, yz, xz, đúng quy ước tensor (ixy = −Σmxy) và đúng chiều định lý trục song song.
- Kiểm độc lập: dựng tensor quanh gốc từ mesh từng body (mật độ = khối lượng manifest / thể tích) và so với Fusion raw:
  - đùi: Ixx 9.978 / 9.965; Iyy 8.143 / 8.102; Izz 2.064 / 2.093; Iyz −2.706 / −2.802 kg·cm²; ixy, ixz trùng. Phần chênh ~2 % do chốt hông 2.2 g không ghép được mesh.
  - cẳng: trùng tới 3 chữ số.
- Dấu Iyz âm đúng với ȳ·z̄ > 0, nên quy ước tensor đúng.
- MJCF `fullinertia` (ixx, iyy, izz, ixy, ixz, iyz) và URDF khớp JSON.
- Iyy đùi tại hông 1.44 → 0.81 ×10⁻³ (−43.7 %). Cẳng quanh gối 2.14 → 2.77 ×10⁻⁴ (+29.4 %).

**Khối lượng:**
- Nhựa đùi 68.18 + 25.64 = 93.82 g; 2 ổ 14.52 g; cơ cấu 6.95 g; đùi 181.8 g.
- Cẳng 24.68 + 8.37 + 9.42 + 1.55 + 1.61 + 0.33 + 1.31 = 47.27 g.
- Tổng 2651.6 g (manifest 2651.76).

**Trọng tâm / mô-men đứng:**
- MuJoCo (stand_pose hip 0.6938, knee −1.2150): COM **x −11.81 mm**, y +0.12, cao 220 − 23 = **197 mm** ✓.
- Mô-men gối tĩnh: 6.8 N/chân × 64.7 mm ≈ **0.44 N·m** ✓ (0.43–0.45).

**Va chạm:**
- Chạy lại toàn bộ `check_collisions.py`: A–E trùng tài liệu.
- Bổ sung phép **C′** (`linkC.py`): thêm tay quay/chốt/đai ốc/thanh của chân FL và RL theo góc gối, so với cẳng/đùi chân kia và với cơ cấu chân kia, trên 144 tư thế C + 80 tư thế trot D. Chỉ 2 tư thế chạm (thanh RL – cẳng FL ở hipF 1.20, kneeF −0.35, hipR 0.00), và cả 2 **đã nằm trong 14 tư thế C** vốn có cẳng–cẳng chạm. Trot D: không chạm.
- → Hạn chế D-051 **không tạo thêm** tư thế chạm trên lưới C/D. Lưới E chưa kiểm phần này.

**Khác:**
- Chân trái y = −u ✓.
- Tâm khớp giữ nguyên l1 120, l2 130 ✓ (test FK pass).

## 5. Rủi ro còn lại: thanh đẩy (A) so với servo đặt ở gối (v2.2) [nhận định, có số ở chỗ ghi]

| Khía cạnh | v2.3 thanh đẩy | v2.2 servo ở gối |
|---|---|---|
| Uốn trục servo | Chỉ lực thanh × ~8 mm: trot ~0.4–0.6 N·m [ước tính], kẹt 2.0 N·m | Lực bàn chân × cánh tay đòn: 1.2 N·m p99 (D-038) |
| Quán tính cả chân quanh hông | −10…−15 % trong dải đi [đã kiểm] | — |
| Rơ gối | Thêm 0.3–1.8° (khe 0.1–0.3 mm) + mòn lỗ nhôm [đã kiểm hình học] | Chỉ rơ hộp số |
| Số khớp/chi tiết mới mỗi chân | +2 ổ, 2 chốt, 1 tay quay, 1 thanh, 1 trục vai, 1 ống đệm | — |
| Điểm hỏng mới | Chốt dưới (R2), ổ ngoài (R3), điểm chết (R6) | Trục servo / horn |
| Lắp horn | Lệch răng (bước 14.4°) gộp vào offset firmware như v2.2, nhưng còn phải đo lại đường cong β(θ) vì sai số chế tạo (R12). Lắp sai pha thì vẫn cách điểm chết ≥ 18° | Lệch răng gộp vào offset |
| Đi dây | Tốt hơn: dây servo gối ra sát hông, không qua gối (chưa kiểm bằng ống Ø2.5 — CAD_AUDIT §6) | Dây đi từ gối lên |
| Bảo trì | Thay servo phải tháo nửa đùi ngoài + chốt trên. Thêm điểm phải kiểm định kỳ (độ chặt đai ốc chốt, mòn lỗ) | Đơn giản hơn |
| Mô phỏng | Tỉ số 1 nên giữ được URDF; thiếu rơ/ma sát/sai số tỉ số (R12) | Mô hình trực tiếp |

Đánh giá chung [nhận định]: với servo 25 kg, lợi ích của phương án A là có thật nhưng **khiêm tốn**. Lợi ích chính là **bỏ uốn do lực bàn chân khỏi trục servo**. Chân nhẹ hơn khoảng 15 %, đùi trông mỏng hơn ở 1/3 dưới. Đổi lại là 4 mặt quay và vài chi tiết chịu lực tập trung mới. Phương án A **đáng giữ nếu sửa R1 + R2 + R4** (chi phí nhỏ, không đổi động học). Nếu không sửa được R1 bằng horn thật, phương án A mất khoảng 0.3 rad hành trình gập gối.

## 6. Khuyến nghị (theo thứ tự)

1. **R1:** đo horn thật, mô hình horn + vít vào CAD, chọn kiểu nối (horn tay đơn làm tay quay, hoặc moay-ơ kẹp Ø ≤ 11), quét lại `check_knee_linkage.py`. Nếu hành trình giảm thì cập nhật `KNEE` trước khi huấn luyện trên Ubuntu.
2. **R2:** thiết kế lại chốt dưới: vai chốt nằm trong bạc ép vào cẳng, hoặc ụ nâng mặt cẳng để cánh tay đòn ≤ 1.25 mm; chốt 12.9. Thêm dòng tính (mô-men + mỏi) vào `linkage_strength_v2_3.py`.
3. **R3 + R4:** sửa công thức tải ổ theo công-xôn; thêm ống đệm trong 5/8 × 19 mm; chỉ định trục 12.9.
4. **R5 + R6:** doa Ø4 H7/H8 hoặc bạc đồng; vai chốt = chồng lớp + 0.1–0.2 mm; đệm căn ở chốt dưới; **chặn cứng** β ≈ 0.30 / 2.65; kẹp xung servo ở tầng driver.
5. **R7 + R10:** chạy `mechanics_check` v2.3 (Ubuntu) để lấy p99 lực thanh, rồi kiểm mỏi chốt, tay quay, trục servo. Thêm trường hợp va đập ~2 × kẹt.
6. **R8, R9, Y1, Y2:** sửa câu chữ trong D-044/D-045/D-048/D-051, CAD_AUDIT §1–§4, chú thích `gen_model.py` dòng 44 ("29 mm = 2/3 bản v2.2"), để báo cáo TTCS không phóng đại.
7. **R12:** thêm DR offset/rơ/ma sát gối khi huấn luyện lại. Sau khi lắp, đo β(θ_servo) ở 5–7 điểm.
8. **R11:** xác nhận `.f3d` và `stl_print/` tồn tại trước khi gửi cắt/in.

## 7. Giới hạn của rà soát này

- Vật liệu, giới hạn bền, C0r ổ và giới hạn mỏi ren đều là giá trị tham khảo, chưa tra catalogue cụ thể và không có thử mẫu.
- Không mở STEP/Fusion. Mọi đo hình học dựa trên STL đã xuất (tessellation ~0.01 mm).
- Không chạy mô phỏng động lực học (mechanics_check, huấn luyện); không kiểm phần điện tử §8b ngoài việc đối chiếu chéo với CAD_AUDIT §5.
- Phép C′ chỉ phủ lưới C (144 tư thế bên trái) và D (80), chưa phủ E. Chân phải được coi là đối xứng gương.
