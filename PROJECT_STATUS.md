# PROJECT STATUS — cập nhật 18/12/2026 sáng (v2.3 xong CAD + mô phỏng + huấn luyện TTCS; nhánh Git `v2_3` chưa push; tiếp theo: báo cáo)

## Trạng thái 18/12/2026 sáng — v2.3 xong mô phỏng + huấn luyện TTCS
| Hạng mục | File | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|---|
| Mô hình mô phỏng "thật" (bàn chân R25 D-059, gối vòng kín D-060) | `models/scene_linkage.xml`, `models/tnq12_linkage.xml`, file bước `docs/qua_trinh/v2_3/11_*.md` | T, H, S | 2.861 kg; chuỗi kiểm trùng byte trước/sau (B-21); kiểm lại trên Windows 18/12: `gen_model` 2.861 kg (`models/` không đổi), `check_urdf` 11/11, `pytest` 5 passed, va chạm CSV trùng byte, 6 tư thế 0 va chạm — trùng |
| Cơ học + dáng đi gốc 10 hướng | `docs/qua_trinh/v2_3/12_*.md`, D-061 | S | B-22…B-24; 0 ngã |
| Huấn luyện v2.3 (12 lượt `_v23`: tiến + đa hướng, có/không DR × 3 seed × 3M) | `docs/qua_trinh/v2_3/13_*.md`, `14_*.md`, D-062, D-056 chốt | S | Ubuntu 17/12; mọi lượt mã thoát 0 |
| LỆNH CHUẨN TTCS (B1–B5): ví dụ PPO Leika, hàm thưởng Leika, huấn luyện tiếp 6M, đánh giá 3M vs 6M | `docs/qua_trinh/v2_3/15…19_*.md`, `results/v2_3opt/`, D-063 | S | B-31…B-36, H-28…H-34; 1 000 lượt đánh giá 0 ngã |
| **Policy chọn (báo cáo + robot thật)** | `policies/ttcs_fwd_dr_v23opt/` = `policies/ttcs_fwd_dr_v23opt_hw/` (**3M seed 0**) | S | D-064 (lần 3): điểm D-043 1.929; 0.15 m/s 10/10, bão hoà 8.1 %; độ vững 65/70. Bản cũ giữ: `_hw_6Ms0_cu`, `_hw_6Ms2_cu` |
| Hình / video cho báo cáo | `results/v2_3opt/fig/` (5 hình 300 dpi), `results/v2_3/video/demo_ttcs_v23.mp4` (69 s) | S | mọi số là mô phỏng |
| Số liệu cho báo cáo | `docs/07_ket_qua_cho_bao_cao.md` mục "v2.3" + "v2.3opt"; danh mục hình/bảng `docs/qua_trinh/v2_3/00_danh_muc_hinh_bang.md` | T | |
| Git | nhánh `v2_3` (Windows = Ubuntu tới df01136, nhận qua bundle 18/12) | T | **chưa push** (D-058: chỉ push khi Thắng nói "đã xong, push"); `main` giữ v2.2 |
| Phần cứng | — | ❌ | servo thật chưa đo; ma sát bàn chân chưa đo |

### Việc còn mở (18/12)
1. ✅ 18/12 **Chat:** viết bù file bước CAD v2.3 `docs/qua_trinh/v2_3/01…09_*.md` (H-01…H-19, B-01…B-19).
2. ✅ 18/12 (Chat xuất, Code áp màu) **Chat:** bảng màu Fusion cho 37 body linh kiện điện tử (`models/meshes_v2_3/vis/vis_groups.json`, khoá `unknown_bodies`).
3. **Chat:** báo cáo TTCS Word 60–80 trang + slide 20–25.
4. **Chat:** dạy Thắng toàn bộ dự án (`docs/hoc/`).
5. **LỆNH 2:** chỉ làm khi Thắng giao (file lệnh chưa có trong repo).
6. Push GitHub: chờ Thắng.


> **16/12 tối (D-058):** việc v2.3 nằm trên **nhánh Git `v2_3`** (chỉ trên máy, chưa push); `main` giữ v2.2. Mục lục + so sánh v2.2 ↔ v2.3: `v2_3_2026-12-16/README.md`; mô hình v2.2 để so sánh: `models/archive_v2_2/`. Kiểm tái lập trên Windows (hình học, không mô phỏng): `gen_model` 2.861 kg, `check_urdf` 11/11, `pytest` 5 passed, va chạm A 0 / B 900-0 (khe 3.0 mm) / C 24 sát / D 0 / E 0, gối 0 chạm (điểm chết 25.5°), 6 tư thế 0 tự va chạm (khe đáy 158 mm), dáng đi như D-056 — trùng số Chat ghi.

## Thay đổi 16/12/2026 — CAD v2.3 (chi tiết: `v2_3_2026-12-16/CAD_AUDIT_v2_3.md`, D-044…D-051)
| Hạng mục | File | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|---|
| **CAD v2.3** | document Fusion "quadruped-hound robot" (timeline 1682, **chưa lưu**), `cad/v2_3/TNQ12_v2_3.f3d` | T, M, H | 223 body, 2 716 g; chồng lấn 0 (tư thế đứng); đùi thân dưới 29 mm (2/3), servo gối + thanh đẩy 1:1 |
| STEP / STL in / ảnh / bản vẽ 2D | `cad/v2_3/` | T, H | 13 STEP link + lắp; 41 STL in; 23 ảnh; PDF bản vẽ tự sinh |
| URDF/MJCF v2.3 | `models/tnq12.{urdf,xml}`, `models/meshes_v2_3/` | T, M, C, H | `check_urdf` 11/11, 2.836 kg; trọng tâm → stance −12.9 mm; gối −2.20…−0.35 (D-052) |
| Va chạm | `results/collision_v2_3.csv`, `results/knee_linkage_v2_3.json` | H | 900 tư thế 0 vi phạm (khe 3.2/3.0 mm); cơ cấu gối toàn hành trình 0 chạm |
| Độ bền cơ cấu gối | `02_DESIGN/calc/linkage_strength_v2_3.py`, `results/strength_v2_3.json` | H (tính) | sau rà soát độc lập: SF nhỏ nhất 1.1–1.4 (ép mặt PETG lỗ chốt cẳng) → cần ống lót đồng; `v2_3_2026-12-16/INDEPENDENT_REVIEW_v2_3.md` |
| **Bàn chân ủng TPU** (D-054) | `cad/tools/v23_foot_paw.py`, `cad/v2_3/stl_print/*foot_paw*` | T, H | 11.0 g/chân; điểm chạm khi đứng trùng cầu R15 mô phỏng; in úp miệng ủng 3.5 % mặt hẫng; **ma sát chưa đo** |
| Khoang thân / tư thế | `v2_3_2026-12-16/BODY_SPACE_POSTURES_v2_3.md`, `results/postures_v2_3.json` | H (tính) | 6 tư thế 0 tự va chạm; Jetson/Pi 5 không vừa trong thân → đế tải trên nắp (chưa vẽ) |
| **Thân sâu 8 mm, khoang pin 170 × 54 × 30.5** (D-057) | `v2_3_2026-12-16/BODY_SPACE_POSTURES_v2_3.md` mục 1–2 | T, H | vừa 2S 5000 (139 × 47 × 26) và 3S 2200; 34 lỗ M3 trên nắp cho đế tải; URDF 2.861 kg |
| **Tách v2.3 khỏi v2.2** (D-058) | nhánh Git `v2_3`, `v2_3_2026-12-16/` (README + 3 báo cáo thiết kế), `models/archive_v2_2/` | T, H | commit cục bộ trên `v2_3`, chưa push; `main` không đổi |
| Hướng dẫn A–Z cho Thắng | tài liệu Docs + `docs/hoc/HUONG_DAN_A_Z.md` | T | |
| Đi đa hướng (hình học) | `scripts/check_gait_directions.py`, `results/gait_directions_v2_3.json` | H (tính) | tiến/lùi/quay/chéo OK; ngang ≤ 0.05 m/s (abad, D-056); **ổn định động chưa kiểm** → Code |
| Xuất CAD | `cad/tools/export_v2_3_fusion.py` + `cad/v2_3/material_map.json` | T, H | D-055: luôn xuất bằng script (áp lại vật liệu) |
| Tải servo khi đi, huấn luyện, đánh giá, video | — | ✅ 17/12 | đã chạy trên Ubuntu — xem mục "Trạng thái 18/12/2026 sáng" ở đầu file |

---

## Trạng thái v2.2 (11/12/2026) — giữ để tham chiếu

> Ghi chú (12/12/2026): thư mục `ban_cu/` (bản cũ v0–v2.1, kết quả pilot, tài liệu lưu) đã bỏ khỏi nhánh `main` và được giữ nguyên ở nhánh Git **`luu_tru_ban_cu`** — mọi đường dẫn `ban_cu/...` dưới đây xem ở nhánh đó (`git switch luu_tru_ban_cu` hoặc `git show luu_tru_ban_cu:<đường dẫn>`).

Bản 05/12 lưu ở `ban_cu/docs_archive/PROJECT_STATUS_2026-12-05.md`.
Mức trạng thái: **T**ạo file · **M**ở được · **C**ú pháp/cấu trúc đã kiểm · **H**ình học đã kiểm · **S**ô phỏng đã kiểm · **P**hần cứng đã kiểm

| Hạng mục | File | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|---|
| Repo chính, kiến trúc | `01_RESEARCH/*`, D-001, D-027 | T | Leika (firmware + điện tử) + họ SpotMicro (cơ khí) |
| Chốt servo | `02_DESIGN/SERVO_INTERFACE_SPEC.md` | T | ⚠️ lỗ tai, horn chưa đo thật |
| **CAD v2.2** | document Fusion "quadruped-hound robot" **v3** (đã lưu 11/12), `cad/v2_2/TNQ12_v2_2.f3d` | T, M, H | 154 body, 2 599 g; chồng lấn 0; STEP 154 = 154; khe ≥ 1.5 mm trên 900 tư thế (`results/collision_v2_2.csv`) |
| STEP / STL in | `cad/v2_2/*.step`, `cad/v2_2/stl_print/` (41) | T, H | chưa slicing thử |
| Ảnh kỹ thuật Fusion | `cad/v2_2/images/` (22) | T | phối cảnh, trước, cạnh, trên, dưới, sau; phân rã ×3; chi tiết khớp ×6; nội thất ×2; đi dây ×4 |
| **Bản vẽ 2D** | `cad/v2_2/drawings/TNQ12_v2_2_ban_ve_chi_tiet.pdf` | T, H | 16 trang, tự sinh từ STEP v2.2 |
| Rà soát 12 câu hỏi/chi tiết | `02_DESIGN/DESIGN_REVIEW_v2_2.md` | T | |
| Đánh giá kỹ thuật + rà soát độc lập | `02_DESIGN/CAD_AUDIT_v2_2.md`, `02_DESIGN/INDEPENDENT_REVIEW_v2_2.md`, `results/mechanics/` | H, S | độ bền lát cắt 1 mm + xoắn + Kt; tải servo 7 nhiệm vụ + độ nhạy (mô hình servo có giới hạn theo tốc độ) |
| **Động học FK/IK** | `02_DESIGN/KINEMATICS.md`, `robotdog/kinematics.py`, `scripts/verify_kinematics.py` | C, H, S | K1/K2 ~1e-13 mm; K3 so với Fusion ≤ 0.19 mm; K4 ngoài vùng an toàn |
| URDF + mesh | `models/tnq12.urdf`, `models/meshes_v2_2/` | T, M, C, H | `check_urdf.py` 11/11; 2.719 kg |
| MJCF | `models/tnq12.xml`, `scene.xml` | T, M, S | pytest 5/5; dáng đi gốc đạt 0.1/0.15 m/s, **không đạt 0.2 m/s** (trôi ngang) |
| Giới hạn khớp | `robotdog/config.py → joint_limits()` | H, S | D-036 (abad trước vào 0.06, hip sau ≤ 1.6) |
| Điện tử | `02_DESIGN/ELECTRONICS.md` §8–9, `BOM.csv` | T, H (vị trí CAD) | chưa có sơ đồ KiCad; an toàn sạc D-034 |
| Môi trường RL / huấn luyện | `robotdog/env.py`, `robotdog/servo_model.py`, `scripts/train.py`, `scripts/run_all_training.sh` | C, S | ✅ 11/12 Ubuntu: residual có/không DR × 3 seed × 3M bước, 0 episode ngã; vx_range 0–0.15 (D-040); sửa DR ma sát (D-041); reward v1 (D-042). ⚠️ explained_variance ≈ 0 (hạn chế) |
| Video / đồ thị / policy / đánh giá | `results/eval_suite/`, `results/*_vx0.15.mp4`, `policies/` | S | ✅ 11/12: bảng so sánh, lưới độ vững, heatmap, có nhiễu, reward ±SD 3 seed, vết khớp, 3 video; policy `nodr_s0` (tiêu chí) + `dr_s1` (khuyến nghị phần cứng, D-043). Số liệu: `docs/07` |
| Báo cáo Word / slide | — | ❌ | **đủ số liệu** (11/12) → Chat viết từ `docs/07` |
| Git | `.gitignore`, `.gitattributes` | T | Ubuntu đẩy sang remote cục bộ `windows` (ổ E:, nhánh `ubuntu`); **chưa đẩy GitHub** |
| Phần cứng | — | ❌ | |

## Việc tiếp theo (theo thứ tự) — bản 11/12, đã thay bằng "Việc còn mở (18/12)" ở đầu file
1. ✅ Document Fusion đã lưu v3 (11/12).
2. **Bạn:** quyết định cách chuyển sang Ubuntu (USB hay GitHub — cần bạn cho phép mới đẩy).
3. ✅ **Ubuntu (11/12):** cài đặt, kiểm, huấn luyện 6 lượt, đánh giá, video, đồ thị (`docs/07`). Tiếp (đề tài 2): tách DR theo thành phần, huấn luyện dài hơn, critic bất đối xứng.
4. Báo cáo TTCS + slide từ kết quả.
5. Khi có linh kiện: đo servo (mô-men kẹt, lỗ tai, horn), module điện tử → chỉnh CAD → in thử 1 chân.
