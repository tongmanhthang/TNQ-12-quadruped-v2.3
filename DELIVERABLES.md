# DELIVERABLES — sản phẩm phải nộp và trạng thái thật (cập nhật 12/12/2026, CAD v2.2)

> Ghi chú (12/12/2026): thư mục `ban_cu/` (bản cũ v0–v2.1, kết quả pilot, tài liệu lưu) đã bỏ khỏi nhánh `main` và được giữ nguyên ở nhánh Git **`luu_tru_ban_cu`** — mọi đường dẫn `ban_cu/...` dưới đây xem ở nhánh đó (`git switch luu_tru_ban_cu` hoặc `git show luu_tru_ban_cu:<đường dẫn>`).

Trạng thái: ✅ có và đã kiểm · 🟡 có bản thử / cần làm lại trên Ubuntu · ❌ chưa có. Bản 05/12: `ban_cu/docs_archive/DELIVERABLES_2026-12-05.md`.

| # | Sản phẩm | File | Trạng thái | Kiểm chứng / còn thiếu |
|---|---|---|---|---|
| 1 | **CAD 3D gốc** | `cad/v2_2/TNQ12_v2_2.f3d`; document Fusion "quadruped-hound robot" | ✅ | 154 body, vật liệu đủ; document đã lưu v3 |
| 2 | **STEP** | `cad/v2_2/TNQ12_v2_2_assembly.step` (tư thế đứng), `cad/v2_2/step_links/*.step` (13) | ✅ | 154 solid = 154 body |
| 3 | **Bản vẽ 2D** | `cad/v2_2/drawings/TNQ12_v2_2_ban_ve_chi_tiet.pdf` | ✅ (tự sinh) | lắp tổng + 15 chi tiết; nếu GVHD cần khung tên trường → Fusion Drawing (docs/03) |
| 4 | **Hình trình bày kỹ thuật trong Fusion** | `cad/v2_2/images/`: `iso`, `iso_back`, `front`, `right`, `top`, `bottom`; **phân rã** `exploded_iso/_iso_back/_front`; **chi tiết cơ cấu** `detail_abad_joint`, `detail_shoulder_bracket_iso/_below`, `detail_knee_servo_in_thigh(_iso)`, `detail_thigh_inner_face`, `detail_tail_power`; `interior_top/_iso`; **đi dây** `wire_route_FL_iso/_front/_bottom/_side_cut` | ✅ | chụp trực tiếp từ viewport Fusion |
| 5 | File in 3D | `cad/v2_2/stl_print/*.stl` (41) | ✅ | chưa slicing thử |
| 6 | **Động học FK/IK** | `02_DESIGN/KINEMATICS.md` + `scripts/verify_kinematics.py` + `results/kinematics/` | ✅ | công thức, hệ toạ độ, giới hạn, ngoài vùng; sai số so với CAD ≤ 0.19 mm, có giải thích |
| 7 | **URDF** | `models/tnq12.urdf` + `models/meshes_v2_2/` | ✅ | 11/11 PASS |
| 8 | **MJCF** | `models/tnq12.xml`, `models/scene.xml` | ✅ | đứng vững, dáng đi gốc không ngã |
| 9 | **Môi trường mô phỏng / huấn luyện + mã RL** | `robotdog/`, `scripts/`, `tests/` | ✅ | pytest 5/5; GitHub private https://github.com/tongmanhthang/tnq12 (11/12) |
| 10 | Rà soát thiết kế + đánh giá kỹ thuật + rà soát độc lập | `02_DESIGN/DESIGN_REVIEW_v2_2.md`, `02_DESIGN/CAD_AUDIT_v2_2.md`, `02_DESIGN/INDEPENDENT_REVIEW_v2_2.md`, `results/mechanics/`, `results/collision_v2_2.csv` | ✅ | còn [chưa kiểm]: giá vai, ngã, mỏi, insert, servo thật |
| 11 | **Policy đã huấn luyện** | `policies/ttcs_residual_nodr_s0/`, `policies/ttcs_residual_dr_s1/` | ✅ 11/12 | 6 lượt × 3M bước; tiêu chí chọn D-043, `policies/README.md` |
| 12 | **Video** | `results/media/compare_3ctrl_vx0.15.mp4`, `results/gait_vx0.15.mp4`, `results/ttcs_residual_{nodr_s0,dr_s1}_vx0.15.mp4` | ✅ 11/12 | một lượt minh hoạ, 10 s; số tổng hợp ở `results/eval_suite/` |
| 13 | **Đồ thị reward + số liệu** | `results/eval_suite/` (reward 3 seed, bảng có KTC 95 %, độ vững, nhiễu), mục lục `results/README.md` | ✅ 11/12 | số liệu + nhận xét: `docs/07_ket_qua_cho_bao_cao.md` |
| 14 | BOM + điện tử | `BOM.csv`, `02_DESIGN/ELECTRONICS.md` | ✅ ước tính | chưa báo giá thật, chưa sơ đồ KiCad |
| 15 | Báo cáo TTCS + slide + tài liệu bảo vệ | — | ❌ | Chat viết từ `docs/07` + `results/` |
