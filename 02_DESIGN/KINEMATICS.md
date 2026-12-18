# Động học chân TNQ-12 (CAD v2.2 → v2.3) — FK, IK, kiểm tra

> **v2.3 (16/12/2026, D-044):** servo gối dời lên đùi và truyền xuống gối bằng tay quay + thanh đẩy **hình bình hành tỉ lệ 1:1**. Chuỗi khớp, kích thước (d 72, l1 120, l2 130) và mọi công thức FK/IK bên dưới **giữ nguyên**; chỉ thêm quan hệ servo ↔ gối ở mục 1b. Ảnh: `cad/v2_3/images/TNQ12_v2_3_detail_knee_linkage_FL_iso.png`.

Mã nguồn: `robotdog/kinematics.py` · kiểm tra: `scripts/verify_kinematics.py` (kết quả `results/kinematics/`), `tests/test_kinematics.py`.
Mức bằng chứng: **[đo CAD]** đo trong Fusion · **[tính]** chạy chương trình · **[ước tính]**.

---

## 1. Cấu trúc cơ khí mà công thức phải khớp

Mỗi chân có 3 khớp quay nối tiếp, đúng như CAD (xem ảnh `cad/v2_2/images/TNQ12_v2_2_detail_abad_joint.png`, `..._knee_servo_in_thigh.png`):

| Khớp | Servo nằm ở | Trục quay | Đo trong CAD v2.2 |
|---|---|---|---|
| 1. abad (khép/dạng) | trong thân, horn bắt vào giá vai | song song trục **x** thân, qua điểm (±115, ±43) mm | trục abad – mặt phẳng chân: **72.000 mm** [đo CAD] |
| 2. hip (hông) | trong giá vai, horn bắt vào đùi | song song **y**, cách trục abad 72 mm theo y | hip → knee: **120.000 mm** [đo CAD] |
| 3. knee (gối) | v2.2: **trong đùi ở gối**, horn bắt vào cẳng; **v2.3: trên đùi tại z −58, thanh đẩy hình bình hành 1:1 (mục 1b)** | song song **y** | knee → tâm đệm chân: **130.000 mm** [đo CAD] |

Vì gối truyền động trực tiếp (không có cơ cấu 4 khâu), góc gối trong công thức = góc servo gối (sau hiệu chuẩn) — **không** cần biến đổi thanh truyền.  *(đúng cho v2.2; v2.3 xem 1b)*

### 1b. Cơ cấu gối v2.3 — thanh đẩy hình bình hành (D-044)

Hệ đùi (mm, gốc tại trục hông, z dọc đùi xuống âm): trục servo gối S = (0, −58), trục gối K = (0, −120).
Đặt β = −q_knee (URDF) > 0 là góc gập gối; θ_s là góc tay quay trên, θ_k là góc tay đòn dưới, cùng đo từ hướng −z (dọc đùi) về +x.

- Tay quay trên: điểm A = S + r(sin θ_s, −cos θ_s); tay đòn dưới gắn cứng với cẳng: B = K + r(sin θ_k, −cos θ_k), r = 22 mm.
- Thanh đẩy dài L = |SK| = 62 mm và hai tay đòn bằng nhau → SABK là hình bình hành ⇔ **θ_k = θ_s**, thanh AB luôn song song SK (song song đùi).
- Tay đòn dưới gắn trên cẳng lệch δ = 0.0958 rad so với trục cẳng → θ_k = β + δ. Vậy **β = θ_s − δ**: góc gối bằng góc servo trừ hằng số → công thức FK/IK mục 3–4 dùng nguyên, firmware chỉ đổi `offset` khi hiệu chuẩn (mục 6).
- Điểm chết khi θ = 0 hoặc π (A, B thẳng hàng S, K). Với β ∈ [0.35, 2.60] → θ ∈ [0.446, 2.696] rad: cách điểm chết **25.5°** mỗi phía → cơ cấu không thể tự "lật" sang nhánh tứ giác chéo.
- Truyền lực: mô-men gối τ = F · r · sin θ ⇒ lực thanh **F = τ / (r sin θ)**; lớn nhất ở biên hành trình (sin θ = 0.431): 189 N tại 1.79 N·m (giới hạn mô phỏng). Tỉ số truyền mô-men = 1 ở mọi góc (hình bình hành), nên giới hạn mô-men/tốc độ servo trong mô phỏng giữ nguyên.
- Kiểm: `scripts/check_knee_linkage.py` (hình học + va chạm toàn hành trình), `02_DESIGN/calc/linkage_strength_v2_3.py` (bền).

Hai trục hip và knee song song nhau và vuông góc trục abad → chân là chuỗi R–R–R "abad + 2 khâu phẳng", giải được dạng đóng.

## 2. Hệ toạ độ

![](../results/kinematics/workspace_sagittal.png)

| Hệ | Gốc | Trục |
|---|---|---|
| **B** (thân) | tâm thân, ở cao độ trục hip (Fusion: (0, 0, 217) mm khi đứng) | x về trước (đầu), y sang trái, z lên |
| **H_i** (chân i) | trên trục abad của chân i: `p_hip,i = (sx·0.115, sy·0.043, 0)` m, sx = +1 chân trước / −1 chân sau, sy = +1 chân trái / −1 chân phải | song song B |

Biến:

| Ký hiệu | Ý nghĩa | Giá trị |
|---|---|---|
| q1, q2, q3 | góc abad, hip, knee (rad), quy ước URDF/MJCF | — |
| s | +1 chân trái (FL, RL), −1 chân phải (FR, RR) | — |
| d | lệch ngang trục abad → mặt phẳng chân (`abad_offset`) | 0.072 m |
| l1 | đùi: trục hip → trục knee (`femur`) | 0.120 m |
| l2 | cẳng: trục knee → tâm đệm chân (`tibia`) | 0.130 m |
| p = (x, y, z) | tâm đệm chân trong hệ H_i | — |
| (x', z') | toạ độ bàn chân trong **mặt phẳng chân** (mặt phẳng sau khi xoay abad) | — |

Quy ước dấu (đã kiểm với CAD, mục 5 K3):
- q1 > 0: bàn chân đi về phía +y (chân trái dạng ra ngoài, chân phải khép vào trong).
- q2 > 0: đùi xoay **về sau** (bàn chân dịch −x). q2 = 0: đùi thẳng đứng.
- q3 < 0: gối gập, **khớp gối nhô về sau** (giống SpotMicro). q3 = 0: chân thẳng.
- Fusion (as-built joint) dùng dấu ngược: `rotationValue = −q` cho cả 12 khớp.

## 3. Động học thuận (FK) — góc khớp → vị trí bàn chân

Trong mặt phẳng chân (2 khâu phẳng, góc tính từ phương thẳng đứng xuống):

    x' = −l1·sin(q2) − l2·sin(q2 + q3)
    z' = −l1·cos(q2) − l2·cos(q2 + q3)

Mặt phẳng chân cách trục abad một đoạn s·d theo y, rồi cả mặt phẳng xoay q1 quanh trục x:

    x = x'
    y = s·d·cos(q1) − z'·sin(q1)
    z = s·d·sin(q1) + z'·cos(q1)

Vị trí trong hệ thân: `p_B = p_hip,i + p`.
Ví dụ tư thế đứng trong CAD (q = 0, 0.63789, −1.21989): x' = −0.07148 + 0.07146 ≈ 0, z' = −0.20500 → bàn chân thẳng dưới khớp hip 205 mm, đúng thiết kế (tâm đệm cao 12 mm so với sàn, thân 217 mm).

## 4. Động học nghịch (IK) — vị trí bàn chân mong muốn → góc khớp

**Bước 1 — abad (q1).** Hình chiếu của p lên mặt yz phải nằm ngoài vòng tròn bán kính d (vì mặt phẳng chân luôn cách trục abad d):

    r² = y² + z²                          (cần r ≥ d)
    z' = −√(r² − d²)                      (chọn nhánh bàn chân Ở DƯỚI trục hip)
    q1 = atan2(z, y) − atan2(z', s·d)     rồi đưa về (−π, π]

Giải thích: trong hệ đã xoay q1, điểm (y, z) phải trùng (s·d, z'); hiệu hai góc cực là q1.

**Bước 2 — knee (q3)** bằng định lý cos trong tam giác hip–knee–bàn chân, cạnh thứ ba L:

    L² = x² + z'²
    D  = (L² − l1² − l2²) / (2·l1·l2)     (cần |D| ≤ 1)
    q3 = −arccos(D)                        (nhánh gối nhô về sau)

**Bước 3 — hip (q2):** hướng từ hip tới bàn chân trừ góc lệch do gối gập:

    q2 = atan2(−x, −z') − atan2(l2·sin(q3), l1 + l2·cos(q3))

**Kiểm tra giới hạn khớp** (nguồn duy nhất: `robotdog/config.py → joint_limits(kind, leg)`, dùng chung cho URDF/MJCF/IK/môi trường RL):

| Khớp | Chân trái | Chân phải | Vì sao (CAD v2.2, `02_DESIGN/CAD_AUDIT_v2_2.md`) |
|---|---|---|---|
| abad, chân **trước** | −0.06 … 0.40 | −0.40 … 0.06 | vào trong chạm thân ở 0.10 (đùi vung sau hết + gối gập); 0.06 giữ khe ≥ 1.5 mm (D-036) |
| abad, chân **sau** | −0.12 … 0.40 | −0.40 … 0.12 | vào trong tới 0.16 vẫn còn khe 5.5 mm; ra ngoài 0.40 cần hip ≤ 1.60 |
| hip, chân trước | −1.20 … 1.20 | | > 1.2 đùi chạm thân |
| hip, chân sau | 0.00 … 1.60 | | < 0: bàn chân sau chạm cẳng chân trước; > 1.60 cùng abad ra 0.40: đùi cách thân < 1.5 mm (D-036) |
| knee | −2.60 … −0.35 | | −0.35: tránh điểm kỳ dị chân thẳng; −2.60: gập gần hết, quét va chạm v2.1 và v2.2 đều chưa chạm |

**Vùng làm việc** (mặt phẳng chân): L_min = √(l1² + l2² + 2·l1·l2·cos 2.6) = 67.6 mm (gối gập hết), L_max = √(l1² + l2² + 2·l1·l2·cos 0.35) = 246.2 mm (gối −0.35, không duỗi thẳng tới 250 mm) [tính]. Hình trên: toàn bộ điểm đạt được khi abad = 0.

**Điểm kỳ dị:** q3 = 0 (chân duỗi thẳng — Jacobian mất hạng, một sai số nhỏ của điểm đích làm q2, q3 nhảy lớn) → loại bỏ bằng giới hạn gối −0.35 rad. r = d (bàn chân nằm trên mặt phẳng chứa trục abad) → q1 không xác định, IK báo `inside_abad_cylinder`.

**Xử lý điểm ngoài vùng làm việc / vượt giới hạn** (`leg_ik` trả `(q, ok)`; `leg_ik_info` trả thêm lý do):

1. r < d → `inside_abad_cylinder`: đặt r = d (điểm gần nhất trên biên).
2. |D| > 1 → `too_far` (L > l1 + l2) hoặc `too_close` (L < |l1 − l2|): kẹp D vào [−1, 1] → bàn chân dừng trên biên, **giữ hướng** hip → điểm đích.
3. Vượt giới hạn khớp → **chiếu tuần tự**: kẹp q1, tính lại z' của điểm đích trong mặt phẳng chân đã kẹp; kẹp q3; tính lại q2 từ q3 đã kẹp (bàn chân vẫn nằm trên đường hip → đích); cuối cùng kẹp q2.
4. Luôn trả về góc nằm trong giới hạn (an toàn để gửi cho servo) và `ok = False` để tầng trên (dáng đi, RL) biết lệnh không đạt.

Lựa chọn nhánh: IK chỉ trả nhánh "bàn chân dưới mặt phẳng ngang qua hip" (z' < 0) và "gối nhô về sau" (q3 < 0) — đúng tư thế làm việc của robot. Các tư thế bàn chân cao hơn trục hip (chỉ có ở chân trước khi hip rất âm và gối gập mạnh) vẫn đạt được bằng FK nhưng IK không chọn — không dùng khi đi bộ.

## 5. Kiểm tra (mục 3.3) — `python scripts/verify_kinematics.py`

| Mã | Phép thử | Kết quả [tính] | Đánh giá |
|---|---|---|---|
| K1 | 20 000 bộ góc ngẫu nhiên/chân trong giới hạn → FK → IK → FK | sai số vị trí lớn nhất 1.6·10⁻¹³ mm, sai số góc 6·10⁻¹³ rad; 0 lần IK báo lỗi. Chân trước: 3 540 (FL) và 3 634 (FR) / 20 000 mẫu thuộc nhánh "bàn chân trên trục hip" → tách riêng | IK là nghịch đảo đúng của FK trong vùng làm việc; sai số chỉ là làm tròn số thực 64 bit |
| K2 | FK Python so với MuJoCo (`models/scene.xml`), 2 000 bộ góc/chân | sai số lớn nhất 1.3·10⁻¹³ mm | mô hình mô phỏng dùng đúng chuỗi động học của công thức (URDF/MJCF sinh từ cùng `config.py`) |
| K3 | FK Python so với **CAD Fusion**: Fusion đặt 6 bộ góc/chân (24 tư thế, gồm tư thế đứng), đo tâm đệm chân (`cad/v2_2/fusion_fk_measurements.json`) | sai số lớn nhất **0.186 mm**, trung bình 0.10–0.14 mm | công thức khớp cấu trúc cơ khí thật (xem nguyên nhân dưới) |
| K4 | 7 điểm đích ngoài vùng / vượt giới hạn (bảng dưới) | mọi trường hợp: `ok = False`, có lý do, góc trả về nằm trong giới hạn | xử lý ngoài vùng đúng yêu cầu |

**Nguyên nhân sai số K3 (0.19 mm):** đo trong CAD thì 3 độ dài khớp đúng tuyệt đối (72.000 / 120.000 / 130.000 mm) và trục khớp đúng phương; sai lệch đến từ **góc**: Fusion làm tròn giá trị góc khớp đặt bằng API tới bội số của 0.1° (góc giải ngược từ 24 tư thế đo đều là bội của 0.1°, dư < 0.0005°). Ví dụ tư thế đứng: hip 0.63789 rad = 36.548° → Fusion đặt 36.5° (lệch 0.00084 rad), giống hệt ở cả 4 chân → sai số có thành phần hệ thống. 0.00084 rad × 205 mm ≈ 0.18 mm. Không phải sai cấu trúc công thức. Lưu ý: K2 và các độ dài đo trong CAD là kiểm tra **nhất quán** (URDF/MJCF sinh từ cùng `config.py`), không phải kiểm chứng độc lập trên phần cứng.
Trên robot thật sai số sẽ lớn hơn nhiều và do nguyên nhân khác [ước tính, phải đo]: độ rơ bánh răng servo (~0.5–1° → 2–4 mm ở bàn chân), độ phân giải PWM/vùng chết servo, sai lệch lắp horn 25T (1 răng = 14.4° → phải hiệu chuẩn offset theo quy trình mike4192), dung sai in ±0.2 mm, võng cẳng dưới tải (mục 5 của CAD_AUDIT_v2_2).

**K4 — điểm ngoài vùng (chân FL):**

| Điểm đích (mm, hệ H) | Lý do IK báo | Góc trả về (rad) | Bàn chân thật sự tới (mm) | Lệch (mm) |
|---|---|---|---|---|
| (0, 72, −205) bình thường | — | 0, 0.6379, −1.2199 | (0, 72, −205) | 0 |
| (0, 72, −300) quá xa | too_far, joint_limit:knee | 0, 0.1821, −0.35 | (0, 72, −246.2) | 53.8 |
| (0, 30, 0) trong trụ abad | inside_abad_cylinder, too_close | 0, 1.2, −2.6 | (16.3, 72, −65.6) | 79.6 |
| (0, 72, −5) quá gần | too_close | 0, 1.2, −2.6 | (16.3, 72, −65.6) | 62.7 |
| (−240, 72, −50) vượt hip | joint_limit:hip | 0, 1.2, −0.3948 | (−205.6, 72, −133.6) | 90.4 |
| (0, 0, −205) vượt abad vào | joint_limit:abad | −0.06, 0.6406, −1.225 | (0, 59.6, −208.6) | 59.7 |
| (0, 72, −248) gần duỗi thẳng | joint_limit:knee | 0, 0.1821, −0.35 | (0, 72, −246.2) | 1.8 |

## 6. Khi chuyển sang firmware phần cứng (Leika)
- **Tư thế tham chiếu hiệu chuẩn** = tư thế tham chiếu CAD q = (0, 0.6379, −1.2199) rad (bàn chân thẳng dưới hip, cao 205 mm). Tư thế đứng trong mô phỏng khác: q = (0, 0.7064, −1.2123) vì bàn chân dời −14.9 mm theo trọng tâm — không dùng để hiệu chuẩn.
- **v2.3:** tư thế đứng mô phỏng q = (0, 0.6938, −1.2150) (bàn chân dời −12.0 mm, D-049). Servo gối hiệu chuẩn như servo trực tiếp (1:1), nhưng **lắp horn + tay quay khi servo ở góc trung tâm sao cho θ_s = β + 0.0958 rad**; lắp lệch 1 răng 25T (14.4°) làm lệch điểm 0 gối 14.4° và giảm biên điểm chết.
- Góc gửi servo = `offset_i + dir_i · q_i` — offset/dir đo theo quy trình hiệu chuẩn mike4192 (đặt chân về tư thế tham chiếu, ghi xung PWM). **Chưa đo.**
- Quy ước dấu/thứ tự khớp trong firmware Leika có thể khác quy ước URDF ở đây → phải lập bảng ánh xạ khi cài firmware **[chưa kiểm]**.
- IK ở trên là dạng đóng, ~30 phép tính số thực/chân → chạy được trên ESP32-S3 ở 100 Hz dư thừa [ước tính].
