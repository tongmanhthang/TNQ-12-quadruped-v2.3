# cad/ — CAD chó robot TNQ-12

> Ghi chú (12/12/2026): thư mục `ban_cu/` (bản cũ v0–v2.1, kết quả pilot, tài liệu lưu) đã bỏ khỏi nhánh `main` và được giữ nguyên ở nhánh Git **`luu_tru_ban_cu`** — mọi đường dẫn `ban_cu/...` dưới đây xem ở nhánh đó (`git switch luu_tru_ban_cu` hoặc `git show luu_tru_ban_cu:<đường dẫn>`).

**Bản chính hiện tại: `v2_3/` (16/12/2026).** `v2_2/` giữ nguyên để so sánh (đã dùng cho lượt huấn luyện 11/12).

## v2_3/ — bản chính (servo gối trên đùi + thanh đẩy, đùi mỏng 2/3, cẳng cong, đệm R15, điện tử thật)
- `TNQ12_v2_3.f3d`, `TNQ12_v2_3_assembly.step` (tư thế đứng; sàn tại z −3 mm do đệm R15), `step_links/*.step` (13 link, hệ component = hệ link URDF).
- `stl_print/` (chi tiết in PETG/TPU; tay quay + thanh đẩy là **nhôm cắt laser/CNC**, không in) · `images/` (phối cảnh, 6 hướng, nội thất ×3, phân rã toàn bộ ×2 + chân, chi tiết gối/bàn chân) · `drawings/TNQ12_v2_3_ban_ve_chi_tiet.pdf`.
- `body_manifest.json`, `body_counts.json`, `inertial_raw.json` (Fusion), `linkage_check_stl/` (body chân FL cho `scripts/check_knee_linkage.py`).
- Xuất lại: chạy `cad/tools/export_v2_3_fusion.py` trong Fusion (qua API), rồi `python scripts/convert_inertial.py && python scripts/gen_model.py`.
- Đánh giá: `v2_3_2026-12-16/CAD_AUDIT_v2_3.md`, quyết định D-044…D-051.

**Bản trước: `v2_2/`.** Các bản cũ (v0, v1, v2, v2.1, ảnh nháp v2.2) nằm ở `ban_cu/cad/` trên nhánh Git `luu_tru_ban_cu` và **giữ nguyên tên cũ ThangDog** để làm lịch sử (D-039).

Trong Fusion, document **"quadruped-hound robot"** (đã lưu v3, 11/12) chứa mô hình v2.2 với timeline đầy đủ. `v2_2/TNQ12_v2_2.f3d` là bản xuất của document đó.

## v2_2/ — bản trước (huấn luyện 11/12 dùng bản này)
- `TNQ12_v2_2.f3d` (mở bằng Fusion, sửa được), `TNQ12_v2_2_assembly.step` (lắp tổng, tư thế đứng), `step_links/*.step` (13 link, hệ link URDF ở góc khớp 0).
- `stl_print/*.stl` — 41 chi tiết in (PETG/TPU), mỗi body một file.
- `drawings/TNQ12_v2_2_ban_ve_chi_tiet.pdf` — bản vẽ 2D (sinh lại: `python cad/tools/make_drawings.py`).
- `images/` — 22 ảnh chụp từ Fusion: 6 hướng nhìn, 3 phân rã, 6 chi tiết cơ cấu, 2 nội thất, 4 đi dây, 1 đuôi/nguồn.
- `body_manifest.json` (154 body: vật liệu, thể tích, khối lượng), `body_counts.json`, `inertial_raw.json` (số thô Fusion), `fusion_fk_measurements.json` (24 tư thế đo vị trí bàn chân — dùng cho test FK).
- Ghi chú: tên component bên trong file F3D/STEP vẫn là tên lúc dựng (vd. header STEP); không ảnh hưởng gì khi dùng.

## Bản cũ (`ban_cu/cad/` ở nhánh `luu_tru_ban_cu`)
| Thư mục | Phiên bản | Là gì |
|---|---|---|
| `v0/` | v0 (05/12 sáng) | khối concept dựng bằng script (`fusion_script/ThangDog_Build/`) |
| `v1/` | v1 | lần đầu có linh kiện thật; lệch abad 60 → 72 mm |
| `v2/` | v2 | có vật liệu, khoét giảm khối lượng; **có lỗi** mối ghép (`ban_cu/02_DESIGN/CAD_AUDIT_v2_1.md` §2) |
| `v2_1/` | v2.1 (05/12) | sửa mối ghép/lỗ vít/gối đỡ, keel; có bản vẽ 2D. `stl_print/base__tail_1.stl` là file thừa — bỏ qua |
| `v2_2_anh_nhap/` | v2.2 | 7 ảnh nháp khung hình chưa đạt, không dùng |

## Mesh/quán tính cho mô phỏng
`models/meshes_v2_3/` + `models/inertial_cad_v2_3.json` (đang dùng từ 16/12); `models/meshes_v2_2/` + `inertial_cad_v2_2.json` giữ lại để so sánh. Mesh/quán tính các bản cũ ở `ban_cu/models/`.

### Ghi chú 16/12 chiều (D-054, D-055)
- Bàn chân hiện tại: `stl_print/*_calf__foot_paw_TPU_dog.stl`. Các file `*_calf__foot_pad_TPU_R15.stl`, `linkage_check_stl/FL_calf__{foot_pad_TPU_R15,bolt_M3x20_ISO4762_foot,nut_M3_nylock_DIN985_foot}.stl` là bản cũ **không dùng nữa** (giữ lại theo quy tắc không xoá) — đừng in nhầm.
- Xuất từ Fusion: chạy `cad/tools/export_v2_3_fusion.py` (tự áp vật liệu theo `cad/v2_3/material_map.json`). Thêm/đổi tên body thì phải sửa bảng này trước, không thì script dừng.
- `stl_print/base__keel_F.stl`, `base__keel_R.stl` **vẫn dùng** (gân dưới bụng, D-057 hạ 8 mm cùng đáy thân).
