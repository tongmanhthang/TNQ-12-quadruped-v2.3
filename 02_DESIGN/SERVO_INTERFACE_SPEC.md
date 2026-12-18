# Đặc tả servo và giao diện cơ khí — CHỐT trước khi vẽ (05/12/2026)

Trạng thái: ✅ đã xác nhận bằng nguồn tin cậy · ⚠️ lấy từ servo cùng họ/cùng cỡ, cần đo xác nhận · ❌ chưa có nguồn, giả định thiết kế, **bắt buộc đo khi có hàng**.

## 1. Servo mục tiêu
**Nhóm servo:** servo số cỡ chuẩn (standard size 40×20 mm), bánh răng kim loại, trục 25T, 180°. Mẫu cụ thể: **DSSERVO DS3225** (hoặc bản tương đương có cùng thông số). Lý do: thông số trên trang bán (shop Tuyết Nga) trùng DS3225: 0.15 s/60° @5 V, 0.13 s/60° @6.8 V.
**Dự phòng nâng cấp:** DS3235 (35 kg·cm), cùng cỡ vỏ chuẩn → lắp thay thế được **nếu** kích thước tai/trục trùng (⚠️ phải kiểm tra).

## 2. Thông số điện – cơ

| Thông số | Giá trị dùng thiết kế | Nguồn | Trạng thái |
|---|---|---|---|
| Mô-men kẹt (stall) | 21 kg·cm @5 V; **25 kg·cm @6.8 V** (2.45 N·m) | trang bán DS3225 (ayzeze), trùng mô tả shop | ✅ (lấy giá trị thấp hơn) |
| Mô-men kẹt theo datasheet hãng | 24.5 kg·cm @5 V; 28 kg·cm @6.8 V | datasheet DSSERVO DS3225 | ✅ (không dùng để thiết kế — để dự trữ) |
| Tốc độ không tải | 0.15 s/60° @5 V; 0.13 s/60° @6.8 V | trang bán | ✅ |
| Dòng kẹt | 2.1 A @5 V; 2.9 A @6.8 V | datasheet DS3225, servodatabase | ✅ |
| Dòng không tải | 4–5 mA | datasheet | ✅ |
| Điện áp | 4.8–6.8 V → **cấp 6.5 V** | datasheet | ✅ |
| Xung điều khiển | 500–2500 µs, trung tính 1500 µs, deadband 3 µs, 50–333 Hz | datasheet | ✅ |
| Khối lượng | 60 g | datasheet, servodatabase | ✅ |
| Mô-men vận hành liên tục | **không có trong datasheet**. Quy ước thiết kế: ≤ 40% mô-men kẹt (≈ 0.98 N·m) liên tục, đỉnh ≤ 75% (1.84 N·m) | nguyên tắc kỹ thuật (nhiệt, tuổi thọ bánh răng) | ❌ nhận định — xác nhận bằng thử nhiệt độ servo |

## 3. Kích thước giao diện cơ khí (hệ toạ độ servo: trục quay +Z, gốc tại đỉnh trục, thân dài theo +X)

| Kích thước | Giá trị trong CAD | Nguồn | Trạng thái |
|---|---|---|---|
| Thân L × W | 40.0 × 20.0 mm | DS3225 (manuals.plus, servodatabase 39.9×20.1) | ✅ |
| Tổng chiều cao (đáy → đỉnh trục) | CAD 40.5 mm | DS3225 40.4 mm | ✅ (sai 0.1 mm) |
| Chiều dài tai (flange) | 54.5 mm | datasheet DS3218 cùng họ, cùng vỏ | ⚠️ |
| Khoảng cách lỗ theo chiều dài | 49.5 mm | datasheet DS3218; khớp quy ước servo chuẩn | ⚠️ |
| Khoảng cách lỗ theo chiều ngang | 10 mm | datasheet DS3218 | ⚠️ |
| Đáy → mặt tai | datasheet 27.7 mm; **CAD hiện 28.0 mm** (mặt trên tai) | DS3218 | ⚠️ chênh 0.3 mm, nằm trong khe hở 0.3 mm của ổ đặt; sửa theo số đo thật |
| Độ dày tai | 2.5 mm | quy ước servo chuẩn | ❌ đo |
| Đường kính lỗ tai | CAD Ø4.4 (lỗ servo); bắt bằng **vít M3 + long đen** | chưa có số trong nguồn văn bản | ❌ đo |
| Vị trí trục | cách đầu thân 10 mm (lệch tâm 10 mm) | quy ước servo chuẩn; trùng số 10 mm trên bản vẽ | ⚠️ đo |
| Trục ra | spline 25T, Ø~6 mm, cao ~4 mm trên vai | servodatabase (25T) | ✅ 25T; ⚠️ chiều cao |
| Cổ trục (boss) | Ø13 × 3 mm | giả định | ❌ đo |

## 4. Horn và chi tiết tiêu chuẩn
| Chi tiết | Thông số CAD | Trạng thái |
|---|---|---|
| Horn | đĩa nhôm 25T Ø25 × 3 mm, bắt chi tiết nhựa bằng 4 × M3 trên vòng Ø18 | ❌ — servo kèm "tay horn kim loại 25T" dạng thanh; **mua horn đĩa 25T Ø25** hoặc đo tay horn kèm theo rồi sửa |
| Vít horn ↔ trục | M3 × 8 (đi kèm servo) | ⚠️ |
| Ổ bi | 625ZZ 5×16×5 mm (8 cái: 4 đỡ trục abad phía trước, 4 đỡ khớp hông phía ngoài) | ✅ tiêu chuẩn ISO |
| Trục/chốt | thép Ø5 mm (4 chốt abad trên thân, 4 chốt hông trên đùi) | ✅ tiêu chuẩn |
| Vít tai servo | M3 × 10 + đai ốc M3 (48 bộ) | ✅ tiêu chuẩn |

## 5. Yêu cầu mô-men tại khớp (robot 2.23 kg, đứng cao 205 mm) — phân biệt kẹt và liên tục

| Tình huống | Khớp gối | Khớp hông (flexion) | Khớp abad | Nguồn số |
|---|---|---|---|---|
| Đứng 4 chân (tĩnh) | 0.39 N·m (16% kẹt) | ≈ 0 (chân dưới hông) | 0.39 N·m (16%) | tính tay (`design_study.py`) |
| Crawl/walk 8 pha (3 chân chống, tĩnh) | 0.52 N·m (21%) | nhỏ | 0.52 N·m (21%) | tính tay: F = m·g/3 |
| Trot (2 chân chống, tĩnh) | 0.78 N·m (32%) | — | 0.79 N·m (32%) | tính tay: F = m·g/2 |
| Trot mô phỏng (dáng đi mở, chưa RL), trung bình | 1.04 N·m (42%) | 0.88 N·m (36%) | 0.24 N·m | MuJoCo, 6 lần chạy |
| Trot mô phỏng, đỉnh | chạm giới hạn 1.84 N·m ~14% thời gian | | | MuJoCo |

**Kết luận (không khẳng định quá mức):**
- Đứng và crawl: servo 25 kg·cm **đủ theo tính toán** (≤ 21% mô-men kẹt).
- Trot: mô-men trung bình ở gối **vượt nhẹ ngưỡng liên tục 40%** trong dáng đi mở hiện tại → **chưa khẳng định đủ**. Hướng xử lý (theo thứ tự): chỉnh dáng đi gốc + PPO có phạt mô-men (Ubuntu); đo mô-men thật của servo; nếu vẫn thiếu → thay 4 servo gối bằng DS3235 cùng cỡ vỏ.

## 6. Cần đo khi có servo (gửi kết quả để sửa CAD v2)
Thước kẹp 0.02 mm: L, W, H tổng; chiều dài tai; khoảng cách 4 lỗ (dọc/ngang); đường kính lỗ; độ dày tai; đáy → mặt dưới tai; vị trí tâm trục so với đầu thân; đường kính và chiều cao cổ trục; horn: đường kính, độ dày, vị trí/đường kính lỗ; khối lượng servo.
