# Vòng đánh giá độc lập CAD v2.2 — phát hiện và cách xử lý (10–11/12/2026)

> Ghi chú (12/12/2026): thư mục `ban_cu/` (bản cũ v0–v2.1, kết quả pilot, tài liệu lưu) đã bỏ khỏi nhánh `main` và được giữ nguyên ở nhánh Git **`luu_tru_ban_cu`** — mọi đường dẫn `ban_cu/...` dưới đây xem ở nhánh đó (`git switch luu_tru_ban_cu` hoặc `git show luu_tru_ban_cu:<đường dẫn>`).

**Cách làm:**
- Một agent riêng, không tham gia thiết kế, chép repo ra thư mục tạm, chạy lại mọi script và đối chiếu từng con số trong tài liệu.
- Bản gốc (tiếng Anh): `ban_cu/docs_archive/review_v2_2_independent_raw_en.md`.

**Kết quả chung:**
- Mọi con số trong tài liệu chạy lại ra đúng.
- FK/IK, khối lượng, trọng tâm, số đếm va chạm: đúng.
- Vấn đề nằm ở **phương pháp** đằng sau 3 kết luận (servo đủ tải, nhựa đủ bền, giới hạn va chạm an toàn) và 1 vấn đề an toàn LiPo.

| Mã | Phát hiện | Mức | Xử lý | Ở đâu |
|---|---|---|---|---|
| C1 | Sạc LiPo trong thân qua cổng chưa có cầu chì; pin khó lấy ra nhanh | Nghiêm trọng | Cầu chì riêng 10 A cho cổng sạc; NTC đo nhiệt khoang pin; quy trình sạc có giám sát, robot trong túi/hộp chống cháy; ghi rủi ro R0; phương án v2.3 khoang pin tháo từ bụng. **Không** đổi kiến trúc thân ở v2.2 | D-034, ELECTRONICS §8–9, BOM, CAD_AUDIT §10 |
| M1 | Servo trong MuJoCo cho đủ mô-men ở mọi tốc độ; trộn 2 cách đo; điện áp 6.8 thay vì 6.5 V | Lớn | Thêm giới hạn mô-men theo tốc độ (`robotdog/servo_model.py`, bật mặc định trong môi trường RL); `ServoSpec` theo 6.5 V; một cách đo duy nhất (lệnh 50 Hz, tính bão hoà ở mọi bước con 2 ms); bảng độ nhạy armature / kp / damping; kết luận đổi: dáng đi gốc chỉ đạt ≤ 0.15 m/s | D-035, CAD_AUDIT §6 |
| M2 | Đùi: tiết diện vùng cửa sổ rời thành 4 dải; không tính xoắn | Lớn | **Lấp lại các cửa sổ**, khôi phục vách ngăn → mỗi nửa đùi là hộp kín; thêm tính xoắn Bredt (τ 3.4 MPa ở T = 4.9 N·m) | D-028 (sửa), CAD_AUDIT §1, §5 |
| M3 | Trục servo gối chịu uốn bị đánh giá thấp | Lớn | Tính lại từ lực ngang mô phỏng: 1.2 N·m (p99), 3.4 N·m (thiết kế); R3 nâng lên 🔴; phương án ổ đỡ ngoài ghi cho v2.3 (chưa làm vì đổi kiến trúc so với repo chính) | D-038, CAD_AUDIT §5, §10 |
| M4 | Lực ngang "3–5 N" mâu thuẫn mô phỏng | Lớn | Lấy lực 3 phương từ tiếp xúc MuJoCo; **làm dày ống cẳng 10 → 14 mm**; tính võng bằng tích phân theo lát cắt: 1.1 mm (trot p99), 3.3 mm (thiết kế) | D-037, CAD_AUDIT §5 |
| M5 | Tiêu chí va chạm = khe 0; biên ~1° | Lớn | Tiêu chí khe ≥ 1.5 mm (python-fcl) cho cặp không kề; abad vào trong chân trước 0.08 → **0.06**; hip sau max 1.70 → **1.60**; lưới 900 tư thế + trot có lệnh ngang/xoay + nhiễu ±30 mm: 0 vi phạm; quét chân–chân rộng hơn (288 tư thế) → quy tắc chặn trong firmware | D-036, CAD_AUDIT §4 |
| M6 | Kết luận độ bền phóng đại (không Kt, mỏi, ngã; giá vai chưa tính) | Lớn | Thêm Kt = 2.5; bỏ câu "dư bền nhiều lần"; ghi rõ ngã, mỏi, giá vai, keel, giá ổ, insert là **[chưa kiểm]** | CAD_AUDIT §5, R8 |
| m1 | Cắt lát thưa | Nhỏ | 1 mm, lệch 0.25 mm | `structure_check.py` |
| m2 | Giải thích sai số K3 sai | Nhỏ | Sửa: do Fusion làm tròn góc khớp tới 0.1° (có thành phần hệ thống ở tư thế đứng) | KINEMATICS §5 |
| m3 | Ghi nhãn % bão hoà sai | Nhỏ | Bảng mới tách theo hip/knee, một cách đo | CAD_AUDIT §6 |
| m4 | Giải thích lệch trọng tâm sai | Nhỏ | Sửa: do đùi + cẳng của cả 4 chân nằm sau trục hip | CAD_AUDIT §3, D-033 |
| m5 | Servo 6.8 V, khối lượng 62 g | Nhỏ | 6.5 V, 60 g | `config.py` |
| m6 | Lưới mịn không có trong script | Nhỏ | Lưới 225 tư thế/chân nằm trong `check_collisions.py` | |
| m7 | Tài liệu mâu thuẫn nhau | Nhỏ | Sửa: các bước thay pin, kích thước bàn in, tham chiếu §9, PETG 45 so với 30 MPa, phương án cẳng | các tài liệu |
| m8 | Hai định nghĩa tư thế đứng | Nhỏ | Định nghĩa rõ: tư thế tham chiếu CAD = tư thế hiệu chuẩn servo; tư thế đứng mô phỏng tách riêng | CAD_AUDIT §3, KINEMATICS |
| m9 | Không nói trôi ngang; lề đứng 3 chân ≈ sai số trọng tâm | Nhỏ | Ghi vào bảng §6; R6 | CAD_AUDIT §6 |
| m10 | Chi tiết điện: giới hạn dòng buck, cắt áp thấp, phía cắt của MOSFET, cấp ngược qua USB, lắp ổ bi | Nhỏ | Thêm E9–E12 vào ELECTRONICS §9; sửa mô tả lắp 625ZZ | ELECTRONICS, DESIGN_REVIEW §5 |

Chưa làm (có lý do):
- **FEA giá vai và trường hợp ngã.** Ngoài phạm vi TTCS; ghi R8.
- **Ổ đỡ ngoài cho gối.** Đổi kiến trúc; để v2.3 sau khi đo độ rơ trên servo thật.
- **Khoang pin tháo từ bụng.** Đổi khung thân; để v2.3.
