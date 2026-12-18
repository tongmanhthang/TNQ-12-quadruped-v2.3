# CAD v2.1 → v2.2 — tối ưu chi tiết + đánh giá kỹ thuật (10–11/12/2026)

> Ghi chú (12/12/2026): thư mục `ban_cu/` (bản cũ v0–v2.1, kết quả pilot, tài liệu lưu) đã bỏ khỏi nhánh `main` và được giữ nguyên ở nhánh Git **`luu_tru_ban_cu`** — mọi đường dẫn `ban_cu/...` dưới đây xem ở nhánh đó (`git switch luu_tru_ban_cu` hoặc `git show luu_tru_ban_cu:<đường dẫn>`).

Mức bằng chứng: **[đo CAD]** đo bằng script trong Fusion · **[tính]** chương trình trong repo, có file kết quả · **[mô phỏng]** MuJoCo, bộ điều khiển mở (không RL) · **[ước tính]** · **[chưa kiểm]**.
Chạy lại được: `scripts/check_collisions.py`, `scripts/mechanics_check.py`, `scripts/structure_check.py`, `scripts/verify_kinematics.py`, `scripts/evaluate.py --gait-only`, `scripts/check_urdf.py`.
Bản này đã sửa theo **vòng rà soát độc lập** (`02_DESIGN/INDEPENDENT_REVIEW_v2_2.md`; bản gốc tiếng Anh `ban_cu/docs_archive/review_v2_2_independent_raw_en.md`).

**Kết luận ngắn.**
- CAD v2.2 lắp được: 0 chồng lấn, 154 solid STEP = 154 body.
- Giữ khe hở ≥ 1.5 mm giữa thân và chân trong toàn bộ giới hạn khớp mới (900 tư thế lưới, trot, nhiễu bàn chân ±30 mm).
- Có đường dây cho 12 servo và chỗ cho mọi linh kiện điện.
- Kết cấu nhựa đạt ở tải trot (kể cả hệ số tập trung ứng suất). Chưa tính ngã, chưa tính mỏi, chưa tính giá vai.
- **Điểm yếu thật sự là servo** (theo mô hình servo có giới hạn mô-men giảm theo tốc độ, ở 6.5 V, thông số ước tính):
  - Dáng đi gốc bám tốc độ tốt tới **0.15 m/s**.
  - Ở 0.20 m/s: không đạt tốc độ, trôi ngang 1.15 m sau 10 s, servo chạm giới hạn 90 % thời gian.
  - Khi trot, RMS mô-men gối ≈ 43–49 % mô-men kẹt → nguy cơ nóng servo.
  - **Không khẳng định servo 25 kg·cm đủ tải** cho tới khi đo servo thật.
- **Trục servo gối** chịu uốn ≈ 1.2 N·m mà không có ổ đỡ thứ hai — rủi ro 🔴.

---

## 1. Đã sửa gì trong Fusion (v2.1 → v2.2)

| # | Chi tiết | Thay đổi | Lý do | Kết quả |
|---|---|---|---|---|
| 1 | `femur_half_inner/outer` ×4 | lối luồn dây 10 × 20 mm từ khoang servo lên khoang trên + khe ra dây 13 × 5 mm ở mặt trong sát hông; làm lại 2 boss vít ghép z −28/−58 | v2.1 **không có đường cho dây servo gối** | đùi vẫn là **hộp kín** (nửa trong và nửa ngoài mỗi nửa 1 ô kín); vỏ 114.0 → 112.7 g/chân [đo CAD] |
| 1b | (đã bỏ) | bản 10/12 có gộp khoang + 3 cửa sổ giảm khối lượng (−10.8 g/chân) | rà soát độc lập: ở z −35…−69 tiết diện chỉ còn 4 dải góc rời → chịu xoắn rất kém | **đã lấp lại** 11/12 (D-028 sửa) |
| 2 | `calf_link` ×4 | đoạn ống dưới (z −61…−116) dày 10 → **14 mm** theo phương ngang, vẫn rỗng, vách 2.4 mm | cẳng võng ngang nhiều nhất robot (rà soát M4) | 23.5 → 25.4 g; võng ngang giảm (§5) |
| 3 | `shoulder_bracket` ×4 | khe ra dây 10 × 8 (đầu tròn R4) ở sàn ôm servo hông | dây servo hông ra ở mặt đáy servo | −1 g/vai |
| 4 | `tail` | lỗ panel công tắc KCD1 (19.2 × 13.2), XT60 (8.4 × 16.4), JST-XH (10.4 × 6.4) | bật/tắt, sạc không mở nắp (xem §10 về an toàn sạc) | 26.2 → 23.2 g |
| 5 | `deck_upper`, `deck_lower` | khe dây rút 4 × 2.5 mm | giữ module không có lỗ bắt | — |
| 6 | thân | 8 khối linh kiện giữ chỗ (công tắc, XT60, JST-XH, đế cầu chì 25 A, INA219, MOSFET, tụ 2200 µF, cút Wago 221), khối lượng ước tính | đủ chỗ đặt linh kiện + khối lượng cho URDF | +49 g; 0 chồng lấn |
| 7 | giới hạn khớp | abad vào trong **chân trước 0.12 → 0.06 rad**; hip **chân sau 1.70 → 1.60 rad** | tiêu chí khe hở ≥ 1.5 mm (§4, D-036) | 900/900 tư thế đạt |

Document Fusion "quadruped-hound robot" **v3** (lưu 11/12 00:01) = đúng trạng thái trên (đã mở lại đối chiếu: 154 body, 2 599.2 g).

## 2. Kiểm tra toàn vẹn mô hình

| Kiểm tra | Kết quả |
|---|---|
| Chồng lấn thể tích mọi cặp body ở tư thế đứng (giao Boolean > 0.5 mm³) [đo CAD] | **0** (trừ chốt Ø5 ép lỗ Ø4.9 — lắp chặt có chủ ý) |
| Body nhiều mảnh / timeline lỗi | 0 / 0 |
| Số solid STEP = số body Fusion | 146 `MANIFOLD_SOLID_BREP` + 8 `BREP_WITH_VOIDS` = **154 = 154** ✅. Khoang kín bên trong có chủ ý: lõi rỗng `calf_link`, moay-ơ hông `femur_half_inner` — in FDM bình thường |
| URDF/MJCF sinh lại từ CAD v2.2 | `check_urdf.py` 11/11 PASS; `pytest` 5/5 |

## 3. Khối lượng và trọng tâm [đo CAD + tính]

| Hạng mục | v2.1 | v2.2 |
|---|---|---|
| Thân (CAD, gồm 4 servo abad, pin, điện tử) | 1.148 kg | **1.194 kg** |
| Vai / đùi / cẳng (mỗi chân) | 136.5 / 180.6 / 34.8 g | **135.4 / 179.2 / 36.6 g** |
| 4 chân | 1.408 kg | **1.405 kg** (54 % tổng) |
| Tổng CAD | 2.556 kg | **2.599 kg** |
| Phụ cấp dây + vít [ước tính, đặt tại gốc thân] | 0.12 kg | 0.12 kg |
| **Tổng URDF/MJCF** | 2.676 kg | **2.719 kg** |
| Trọng tâm toàn robot khi đứng (so với tâm thân) [tính, MJCF] | x −12.6 mm | **x −14.9, y +0.07, z −25.1 mm** → cao 192 mm trên sàn |

Vì sao trọng tâm lệch về sau 14.9 mm: trọng tâm riêng của thân lệch **ra trước** 1.5 mm; phần lệch về sau là do **cả 4 chân** đứng cùng tư thế gối nhô về sau, nên khối lượng đùi + cẳng nằm sau trục hip ~50 mm (bản trước giải thích sai là "chân sau gập về trước"). Bàn chân đứng dời theo (`stance_x_shift` −14.9 mm).
Khối lượng module điện tử và mật độ in là **ước tính** — cân thật rồi cập nhật vật liệu `TD_mass_*`.

**Hai tư thế đứng, đừng nhầm:**
- **Tư thế tham chiếu CAD = tư thế hiệu chuẩn servo**: q = (0, 0.6379, −1.2199) rad, bàn chân thẳng dưới hip, cao 205 mm. Ảnh, STEP lắp, kiểm chồng lấn, hiệu chuẩn mike4192 đều dùng tư thế này.
- **Tư thế đứng trong mô phỏng**: q = (0, 0.7064, −1.2123), bàn chân dời −14.9 mm theo x để trọng tâm nằm giữa đa giác chống đỡ.

## 4. Va chạm và khe hở [tính, `results/collision_v2_2.csv`]

**Phương pháp:**
- Mesh STL từng link, đặt theo chuỗi động học MuJoCo.
- Cặp link **kề nhau** (thân–vai, vai–đùi, đùi–cẳng) chạm nhau có chủ ý ở mặt horn/ổ → kiểm chồng lấn > 1 mm³.
- Cặp **không kề nhau** (thân–đùi, thân–cẳng, vai–cẳng, chân–chân) → kiểm **khe hở nhỏ nhất ≥ 1.5 mm** (python-fcl).
- Vì sao chọn 1.5 mm:
  - Điểm gần nhất thân–đùi trước nằm cách trục abad ~41 mm; khe giảm 0.41 mm mỗi 0.01 rad.
  - Độ rơ servo 1° [ước tính] → khe đổi ~0.7 mm.
  - 1.5 mm ≈ 2 lần mức đó.
- Bản 10/12 chỉ kiểm "không chồng lấn" (khe 0) — rà soát M5.

| Phép quét | Số tư thế | Vi phạm | Ghi chú |
|---|---|---|---|
| A. Tư thế đứng, mọi cặp | 1 | 0 | |
| B. Lưới từng chân: abad 5 × hip 9 × knee 5 trong giới hạn mới | 900 | **0** | khe nhỏ nhất thân–chân: trước 1.5 mm, sau 1.7 mm |
| D. Trot nền 0.10 / 0.15 m/s | 80 | 0 | |
| E. Trot 0.15 m/s + lệnh ngang ±0.1 m/s, xoay ±0.5 rad/s + nhiễu bàn chân ±30 mm (bao phần dư RL) | 400 | 0 | |
| C. Chân trước × chân sau cùng bên (hip trước nửa sau hành trình × hip sau nửa trước × gối 3 × 3) | 288 | 14 | xem dưới |
| Dây servo (ống Ø2.5) × mọi body (trong Fusion, sau khi sửa đùi) | 2 tuyến | 0 | |

**Tìm giới hạn** (`check_collisions.py --limits`):
- **Chân trước**:
  - Abad vào trong chạm thân ở 0.10 rad (đùi vung ra sau hết + gối gập).
  - Ở 0.06 rad khe còn 1.51 mm → chọn **0.06** (dư 0.04 rad = 2.3°).
  - Giảm hip tối đa không giúp nhiều (hip 0.9 → chỉ được 0.05): điểm gần nằm sát trục abad, do khe thiết kế 4 mm giữa mặt trong đùi và vách thân.
- **Chân sau**:
  - Abad vào trong tới 0.16 vẫn còn 5.5 mm → giữ 0.12.
  - Abad ra ngoài 0.40 + hip 1.70 → đùi cách thân 0.36 mm. Hạ **hip sau tối đa 1.60** → khe 1.74 mm.

**Cái giá:**
- Đứng 3 chân chỉ dời thân được 30 % quãng tới trọng tâm tam giác (trước là 42 %); lề ổn định 13 mm (§6).
- Lệnh đi ngang dựa vào abad bị hẹp hơn.

**C. Chân – chân:**
- Chỉ xảy ra khi **cùng lúc**: hip trước ≥ 0.8 (vung ra sau) **và** hip sau ≤ 0.27 (vung ra trước).
- Chạm cẳng–cẳng tới 2 700 mm³; cẳng trước sát đùi sau 0.03 mm. Có cả trường hợp gối gập vừa (−1.48), không chỉ gối duỗi.
- Trot không dùng vùng này: hip trước 0.50–0.96.
- Trong MJCF có va chạm link–link + phạt `p_selfcol`.
- **Trên phần cứng không có phạt** → firmware phải chặn: trước khi gửi lệnh, tính FK và từ chối lệnh làm hai cẳng cùng bên cách nhau < 10 mm **[chưa viết]**.

## 5. Độ bền, độ cứng, độ võng [tính, `results/mechanics/structure_v2_2.json`]

**Phương pháp và giả thiết:**
- Dầm Euler–Bernoulli, không phải FEA.
- Tiết diện **cắt trực tiếp từ mesh CAD**, mỗi 1 mm (105 lát cẳng, 100 lát đùi).
- Xoắn: công thức Bredt cho ô kín.
- **Tải lấy từ mô phỏng:** lực bàn chân thiết kế = 2 × lực lớn nhất khi trot 0.10–0.20 m/s = Fx 25.1, Fy 26.0, Fz 56.3 N. Phân vị 99 khi trot: Fx 8.3, Fy 8.9, Fz 23.3 N.
- **Uốn trong mặt phẳng chân** ≤ mô-men kẹt servo 2.38 N·m. Chỉ đúng khi servo giữ; khi ngã, hộp số bị quay ngược có thể vượt → **trường hợp ngã chưa tính**.
- **Vật liệu PETG in FDM** [ước tính, đối chiếu datasheet cuộn nhựa thật]:
  - E = 1.6 GPa.
  - Ứng suất cho phép danh nghĩa 15 MPa = bền liên lớp ~30 MPa / hệ số 2. Bản v2 từng ghi 45 MPa — đó là bền kéo theo phương in; v2.2 dùng 30 MPa liên lớp, bảo thủ hơn.
  - Đỉnh ứng suất cục bộ ở lỗ/mép khoang: nhân **Kt = 2.5**, so với 30 MPa.
- **Mỏi chưa tính.** Trot 1.5 Hz = 5 400 chu kỳ/giờ; PETG FDM chịu mỏi kém hơn tĩnh nhiều → giới hạn thời gian chạy thử và kiểm tra nứt.

| Chi tiết | Lát nặng nhất | Ứng suất danh nghĩa | Đỉnh (× Kt 2.5) | Xoắn | Độ võng |
|---|---|---|---|---|---|
| Cẳng `calf_link` | z −20 (ngay dưới moay-ơ gối) | 8.4 MPa (uốn ngang, 26 N) | 21 MPa < 30 | không đáng kể (bàn chân nằm trên trục cẳng) | đầu cẳng, ngang: **1.1 mm** ở lực trot p99 · 3.3 mm ở tải thiết kế; dọc: 1.2 mm ở mô-men kẹt |
| Đùi (uốn: chỉ nửa trong chịu, bảo thủ; xoắn: 2 nửa hộp kín) | z −22 (khe ra dây + boss) | 3.6 MPa | 9.1 MPa | T = 4.9 N·m → τ 3.4 MPa | — |
| Khung thân `chassis_tub` (dầm tựa 230 mm, tải giữa 2 × trọng lượng 53 N) | — | 0.46 MPa | — | — | 0.02 mm |
| Vít horn 4 × M3 vòng R9.05 | — | cắt 66 N/vít; dập lỗ nhựa 5.5 MPa | — | — | — |
| Vít mặt bích servo gối | — | cắt 28 N/vít | — | — | — |
| **Trục servo gối** (không có ổ đỡ thứ 2) | — | mô-men uốn = lực ngang × 130 mm: **1.2 N·m** (trot p99), 3.4 N·m (thiết kế) | — | — | ổ trong servo chưa có thông số → **R3 🔴** |
| Giá vai, keel, giá ổ | — | **chưa tính lại ở tải v2.2** (số v2.1 dùng E 2 GPa, tải 12.5–25 N) | | | **[chưa kiểm]** |
| Kéo nhổ insert M3 trong PETG | — | **chưa có số đo** | | | **[chưa kiểm]** |

Kết luận phần 5:
- Cẳng, đùi, thân, vít đạt ở tải trot (kể cả Kt).
- Biên nhỏ nhất ở cẳng: đỉnh 21 MPa so với 30 MPa (hệ số 1.4).
- Không nói "dư bền nhiều lần".
- Chưa kiểm: ngã, mỏi, giá vai, insert.

## 6. Tải servo và ổn định [mô phỏng, `results/mechanics/mechanics_v2_2.json`, `sensitivity_v2_2.csv`, `results/eval_gait_v2_2.csv`]

**Mô hình servo (D-035, `robotdog/servo_model.py`)** [ước tính, chưa đo]:
- Áp nuôi 6.5 V.
- Mô-men kẹt 24.3 kg·cm = 2.38 N·m: nội suy giữa 21 kg·cm @ 5 V và 25 kg·cm @ 6.8 V (số nhà bán).
- Tốc độ không tải ω0 = 7.70 rad/s.
- Giới hạn mô-men = min(0.75 × kẹt, kẹt × (1 − |ω|/ω0)) khi kéo; khi hãm: 0.75 × kẹt.
- Môi trường RL và mọi phép đo dưới đây dùng cùng một cách chạy: lệnh 50 Hz, bão hoà tính ở mọi bước con 2 ms. Bản 10/12 trộn hai cách đo — rà soát M1.

| Nhiệm vụ | Ngã | Max abad / hip / knee (N·m) | RMS lớn nhất (% kẹt) | % thời gian chạm giới hạn (hip / knee) | Lực bàn chân max Fx / Fy / Fz (N) | Ghi chú |
|---|---|---|---|---|---|---|
| Đứng yên | không | 0.40 / 0.04 / 0.45 | 18 % | 0 | 0 / 0.4 / 6.8 | lề ổn định 113 mm |
| Ngồi xuống (bàn chân cách hip 0.13 m) rồi đứng lên trong 1 s | không | 0.45 / 0.59 / 1.75 | 28 % | 0 | — | thấp hơn 0.13 m: hip trước chạm 1.2 rad |
| Đứng 3 chân (dời thân 30 %, nhấc FL 30 mm, giữ 2 s) | không | 0.95 / 0.53 / 0.94 | 40 % (abad) | 0 | — | **lề ổn định 13 mm** — cùng cỡ sai số trọng tâm ước tính (R6) |
| Trot 0.10 m/s | không | 0.68 / 1.72 / 1.79 | 43 % | 0 / 18 | 4.9 / 8.0 / 23.6 | tốc độ đạt 0.107 m/s, trôi ngang 0.001 m / 10 s |
| Trot 0.15 m/s | không | 1.15 / 1.79 / 1.79 | 47 % | 10 / 28 | 12.6 / 13.0 / 28.2 | đạt 0.160 m/s, trôi ngang 0.42 m / 10 s |
| Trot 0.20 m/s | không | 1.21 / 1.79 / 1.79 | 49 % | 26 / 33 | 9.8 / 10.2 / 25.8 | **không đạt**: 0.159 m/s, trôi ngang 1.15 m / 10 s, chạm giới hạn 90 % thời gian (môi trường RL, 10 s) |
| Trot 0.10 m/s + 0.3 kg trên nắp | không | 0.86 / 1.79 / 1.79 | 46 % | 0 / 19 | 7.4 / 8.0 / 26.4 | |

**Độ nhạy** (trot 0.15 m/s, % thời gian chạm giới hạn, đổi từng thông số ước tính trong MJCF):

| Thông số | Giá trị → % chạm giới hạn |
|---|---|
| armature | 0.002 → 14 · 0.005 → 24 · **0.01 → 37** · 0.02 → 100 |
| kp | 15 → 13 · **30 → 37** · 60 → 64 |
| damping | 0.1 → 85 · **0.3 → 37** · 0.6 → 69 |

RMS ổn định hơn nhiều: 45–66 % kẹt.

Đánh giá:
- **"% chạm giới hạn" phụ thuộc mạnh vào thông số servo ước tính** → không dùng làm tiêu chí đủ/thiếu. Tiêu chí dùng:
  - (a) dáng đi bám được tốc độ lệnh;
  - (b) RMS mô-men so với mô-men kẹt (nhiệt);
  - (c) đỉnh mô-men so với đường đặc tính mô-men – tốc độ.
- **Kết luận trong mô phỏng:** đủ cho đứng, ngồi–đứng, đứng 3 chân, trot ≤ 0.15 m/s; **không đủ cho dáng đi gốc 0.20 m/s**.
- RMS gối 43–49 % mô-men kẹt liên tục khi trot → nguy cơ quá nhiệt.
- Đề xuất cho huấn luyện trên Ubuntu:
  - Dải lệnh vx bắt đầu 0–0.15 m/s.
  - Giữ phạt mô-men.
  - Báo cáo RMS và tỉ lệ chạm giới hạn của policy so với dáng đi gốc.
- **Phải đo servo thật** (bàn thử: tay đòn + cân, đo mô-men kẹt và tốc độ không tải ở 6.5 V, nhiệt độ vỏ sau 5 phút trot) rồi cập nhật `ServoSpec`. Trước khi đo, mọi kết luận trên là của mô hình.

## 7. Không gian lắp đặt [đo CAD]

| Linh kiện | Vị trí (hệ Fusion, mm) | Khe hở nhỏ nhất |
|---|---|---|
| Pin 2S 3000 mAh (130 × 44 × 22) | đáy thân, x ±65, z 179–201 | 0.5 mm tới 2 vách `bulkhead` (lót mút mỏng) |
| Buck SZBK07 20 A (60 × 52 × 25, có quạt) | sàn trên, giữa | **2.0 mm tới nắp** — quạt hút qua khe nắp; nếu nóng: khoét rộng khe nắp hoặc nâng nắp 3 mm |
| ESP32-S3, PCA9685, LM2596, MPU6050 | sàn dưới, trên trụ M2.5 | 1–3 mm |
| INA219, MOSFET cắt servo | sàn trên, cạnh +y | 1–2.5 mm; MOSFET giữ chỗ chạm trụ nắp (0 mm) → dời 2 mm theo module thật |
| Tụ 2200 µF + cút Wago 221 | sàn dưới, x 27–46 | sát nhau (nối trực tiếp) |
| Đế cầu chì 25 A | khoang sau | 1.0 mm |
| Công tắc, XT60, JST-XH | mặt sau đuôi | 3.5 mm giữa các lỗ panel |

Đủ chỗ cho toàn bộ danh sách điện tử của Leika và các phần bảo vệ thêm (ELECTRONICS §8). Không còn chỗ trong thân cho buck thứ hai hoặc NTC đặt sâu; NTC dán lên mặt pin, dây đi theo dây pin.

## 8. Đi dây [đo CAD, ảnh `cad/v2_2/images/TNQ12_v2_2_wire_route_FL_*.png`]

Tuyến đã dựng thành ống Ø2.5 mm trong Fusion (chân FL, chân khác đối xứng) và kiểm **không cắt chi tiết nào** sau khi sửa đùi:

1. **Dây servo gối (~242 mm):**
   - Đầu servo trong đùi → lối luồn lên khoang trên (trong nửa trong của đùi).
   - → Khe 13 × 5 mm ở mặt trong đùi sát hông.
   - → Khe 7.5 mm giữa đùi và servo hông, phía dưới horn hông → vòng xuống dưới giá vai.
   - → Khe 5 mm giữa vách thân (x 88) và giá vai (x 93) → lỗ D10 ở vách đầu thân (y ±20, z 245).
2. **Dây servo hông (~127 mm):** mặt đáy servo hông → khe sàn giá vai → dưới giá vai → cùng khe 5 mm → cùng lỗ D10.
3. **Servo abad:** nằm trong thân, cắm thẳng PCA9685.

Lưu ý:
- Hai dây servo dẹt (~3 × 1.3 mm mỗi dây) đi chung khe 5 mm: xếp dẹt áp vách, dày 2.6 mm < 5 mm — đủ nhưng chật. Ống Ø2.5 trong Fusion chỉ là mô hình kiểm tra đường đi, không phải mô hình bó dây thật.
- Giắc servo (~7.6 × 4.3 mm) lọt khe 13 × 5 mm — luồn giắc trước khi ghép 2 nửa đùi.
- Phải chừa **vòng dây dư** ở 2 chỗ:
  - tại khe ra đùi (đùi quay quanh hip, điểm ra dây cách trục 22 mm);
  - tại khe 5 mm (vai quay ±0.4 rad quanh abad).

## 9. Bảo trì

| Việc | Cách làm trên v2.2 | Thời gian [ước tính] |
|---|---|---|
| Sạc pin | xem §10 / ELECTRONICS §9 — mặc định: **có người giám sát, robot đặt trong hộp/túi chống cháy** | — |
| Thay pin | tháo 2 nắp (12 vít) → sàn trên (4 vít) → sàn dưới (4 vít, nhấc cả cụm mạch) → nhấc pin | 15–20 phút — **đánh đổi**: pin ở đáy để trọng tâm thấp |
| Thay servo gối | tháo vít tâm horn gối (rời cẳng) → 4 vít mặt bích + 2 vít boss → tách nửa ngoài → rút servo | ~10 phút |
| Thay servo hông | tháo đùi (vít tâm horn + rút chốt khỏi ổ ngoài) → 4 vít mặt bích | ~15 phút |
| Thay servo abad | tháo vai (bu lông M5 trục sau + vít tâm horn) → mở nắp → 4 vít mặt bích ở vách | ~20 phút |
| Thay đệm chân TPU | 1 bu lông M3 × 25 | 2 phút |
| Hiệu chuẩn servo (mike4192) | ở **tư thế tham chiếu CAD** (§3); horn 25T tháo/lắp từng răng, vít tâm tiếp cận qua lỗ Ø7 | — |

## 10. Rủi ro còn lại (ưu tiên kiểm khi làm phần cứng)

| # | Rủi ro | Mức | Kiểm / giảm thiểu |
|---|---|---|---|
| R0 | **Sạc LiPo trong thân** (pin khó lấy ra nhanh) | 🔴 | D-034: cổng sạc có cầu chì riêng 10 A, NTC đo nhiệt khoang pin, chỉ sạc khi có người, robot trong túi/hộp chống cháy, sạc cân bằng ≤ 1C; phương án v2.3: khoang pin tháo từ bụng |
| R1 | Servo yếu hơn mô hình, nóng khi trot | 🔴 | đo mô-men kẹt, ω0, nhiệt độ; giới hạn ≤ 0.15 m/s cho tới khi có số đo |
| R3 | Trục servo gối chịu uốn ~1.2 N·m, không có ổ đỡ thứ 2 | 🔴 | đo độ rơ cẳng sau mỗi giờ; **phương án v2.3:** giá chữ C trên nửa ngoài đùi ôm ra ngoài cẳng + ổ 625ZZ + chốt Ø5 vào moay-ơ cẳng (như hông) — chưa làm vì đổi kiến trúc so với repo chính và phải kiểm lại va chạm |
| R2 | Insert M3 tuột khỏi PETG | 🟠 | in mẫu, kéo bằng cân treo |
| R7 | Cẳng trước – cẳng sau đâm nhau trên phần cứng (không có phạt như mô phỏng) | 🟠 | chặn trong firmware (§4 C) |
| R8 | Giá vai / keel / giá ổ chưa tính ở tải v2.2; trường hợp ngã chưa tính | 🟠 | FEA nhanh (Fusion Simulation) hoặc thử thả rơi 0.2 m có che chắn |
| R4 | Cẳng võng ngang (1.1 mm trot, 3.3 mm thiết kế) | 🟡 | đo; phương án ống carbon Ø10–12 |
| R5 | Dây kẹt ở khe 5 mm khi abad quay | 🟡 | chừa vòng dư, quay abad hết hành trình bằng tay trước khi cấp nguồn |
| R6 | Mật độ in và khối lượng module là ước tính → trọng tâm thật khác (lề 3 chân chỉ 13 mm) | 🟡 | cân chi tiết, đo trọng tâm bằng 2 cân, cập nhật `stance_x_shift` |

**An toàn điện trước khi cấp nguồn:** xem `02_DESIGN/ELECTRONICS.md` §9.
