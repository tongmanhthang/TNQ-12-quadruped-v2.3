# MASTER PLAN — TNQ-12 (TTCS 16/11–27/12/2026), lập lại ngày 05/12/2026

> Ghi chú (12/12/2026): thư mục `ban_cu/` (bản cũ v0–v2.1, kết quả pilot, tài liệu lưu) đã bỏ khỏi nhánh `main` và được giữ nguyên ở nhánh Git **`luu_tru_ban_cu`** — mọi đường dẫn `ban_cu/...` dưới đây xem ở nhánh đó (`git switch luu_tru_ban_cu` hoặc `git show luu_tru_ban_cu:<đường dẫn>`).

Đề cương: tuần 1–2 (16/11–29/11) tổng quan + CAD; tuần 3 (30/11–06/12) URDF + mô phỏng; tuần 4–5 huấn luyện; tuần 6 báo cáo. Hôm nay 05/12 → đang cuối tuần 3.

| Giai đoạn | Thời gian | Máy | Việc | Đầu ra / checkpoint |
|---|---|---|---|---|
| G1. Nghiên cứu + chốt | ✅ 05/12 | Windows | 4 repo + 3 repo bổ sung, chốt kiến trúc, chốt servo | `01_RESEARCH/*`, `02_DESIGN/SERVO_INTERFACE_SPEC.md`, `DECISION_LOG.md` |
| G2. CAD chi tiết v2 → **v2.1** | ✅ 05/12 tối | Windows / Fusion | rà soát mối ghép (CAD_AUDIT_v2_1), sửa 12 lỗi, giới hạn khớp đo va chạm, STEP = body | `ban_cu/cad/v2_1/*`; **còn:** đo servo/horn/module thật rồi chỉnh lỗ |
| G3. URDF từ CAD | ✅ 05/12 | Windows | mesh v2, quán tính CAD, collision đơn giản, kiểm tra tự động 11/11 | `models/*`, `scripts/check_urdf.py` |
| G4. Bản vẽ 2D + ảnh | ✅ 05/12 (tự sinh) | Windows / Linux | lắp tổng + 15 chi tiết: 3 hình chiếu, kích thước bao, bảng lỗ, khung tên | `cad/v2_2/drawings/TNQ12_v2_2_ban_ve_chi_tiet.pdf` (bản cũ v2.1 trong `ban_cu/`); tuỳ chọn làm lại bằng Fusion Drawing |
| G5. Cài Ubuntu + kiểm mô hình | 08–09/12 | Ubuntu | cài Python/MuJoCo, `pytest`, `view.py`, điều khiển từng khớp | ảnh/video robot đứng, khớp chạy |
| G6. Dáng đi gốc | 09–11/12 | Ubuntu | giữ tư thế → đứng → nâng từng chân → crawl → trot; chỉnh để đạt ≥ 80% vận tốc lệnh | `ban_cu/results/eval_gait.csv` |
| G7. PPO | 11–18/12 | Ubuntu | huấn luyện residual PPO ≥ 3 triệu bước, chỉnh reward, đánh giá | reward curve, bảng đánh giá, video |
| G8. Báo cáo | 19–27/12 | Windows | Word + PowerPoint bám đề cương, chỉ đưa kết quả đã có | `report/*.docx`, `report/*.pptx` |
| G9. Phần cứng | sau TTCS | — | đo servo → sửa CAD → in → lắp → hiệu chuẩn → firmware Leika | |

Quy tắc: mỗi giai đoạn kết thúc bằng checkpoint trong `PROJECT_STATUS.md`; mọi thay đổi kích thước/linh kiện ghi `DECISION_LOG.md`.
