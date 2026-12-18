"""Sinh bản vẽ 2D chi tiết (PDF, khổ A3 ngang) từ STEP của CAD TNQ-12 (mặc định v2.3; TD_VER=v2_2 sinh lại bản trước, TD_VER=v2_1 bản cũ hơn).

Mỗi trang = 1 chi tiết chế tạo: 3 hình chiếu vuông góc (đứng/bằng/cạnh, phương pháp chiếu góc thứ nhất - E),
nét thấy + nét khuất (HLR từ OpenCascade), kích thước bao, bảng lỗ (đường kính, toạ độ tâm, trục, chiều sâu)
và khung tên. Trang đầu là bản vẽ lắp tổng + bảng kê chi tiết.

Chạy:  python cad/tools/make_drawings.py            (cần: pip install build123d matplotlib)
Đầu vào: cad/<ver>/step_links/*.step  (xuất từ Fusion, đơn vị mm, hệ toạ độ component)
Đầu ra : cad/<ver>/drawings/TNQ12_<ver>_ban_ve_chi_tiet.pdf (bản cũ v0–v2.1 ở nhánh Git luu_tru_ban_cu, thư mục ban_cu/cad/<ver>/)

Giới hạn (nói rõ trong khung tên): bản vẽ TỰ SINH từ hình học CAD; kích thước đo từ mô hình, chưa có dung sai
riêng từng kích thước -> dùng dung sai chung ghi trong khung tên. Bản nộp chính thức nên làm lại trong Fusion Drawing
(hướng dẫn: docs/03_fusion_cad.md) hoặc kiểm từng con số ở đây với mô hình F3D.
"""
from __future__ import annotations

import sys
import warnings
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

from build123d import Compound, GeomType, import_step  # noqa: E402

warnings.filterwarnings("ignore", category=DeprecationWarning)
ROOT = Path(__file__).resolve().parents[2]
import os as _os
VER = _os.environ.get("TD_VER", "v2_3")
VERD = VER[1:].replace("_", ".")
CAD_DIR = ROOT / "cad" / VER if (ROOT / "cad" / VER).exists() else ROOT / "ban_cu" / "cad" / VER
NEW = VER in ("v2_2", "v2_3")
PREFIX = "TNQ12" if NEW else "ThangDog"   # bản cũ giữ tên cũ (D-039)
STEP = CAD_DIR / "step_links"
OUT = CAD_DIR / "drawings"
DATE = {"v2_1": "05/12/2026", "v2_2": "10/12/2026"}.get(VER, "16/12/2026")

# (mã, file STEP, thể tích Fusion mm3 để nhận diện solid, tên, vật liệu, SL, khối lượng g, ghi chú)
import json as _json
MANIFEST = {(m["component"], m["body"]): m for m in _json.loads((CAD_DIR / "body_manifest.json").read_text(encoding="utf-8"))}
# (mã, component/STEP, tên body trong Fusion, tên hiển thị, vật liệu, SL, ghi chú) - thể tích & khối lượng lấy từ body_manifest.json
_P = [
    ("TD-B01", "base", "chassis_tub", "chassis_tub - khung thân (gộp giá pin)", "PETG", 1, "in nằm, miệng hộp hướng lên"),
    ("TD-B02", "base", "bulkhead_F", "bulkhead - vách đỡ servo abad", "PETG", 2, "trước/sau giống nhau, xoay 180°"),
    ("TD-B03", "base", "bearing_bracket_F", "bearing_bracket - giá ổ trục abad sau", "PETG", 2, "trước/sau giống nhau, xoay 180°"),
    ("TD-B04", "base", "keel_F", "keel - dầm bụng nối thân-giá ổ", "PETG", 2, "trước/sau giống nhau"),
    ("TD-B05", "base", "top_cover_front", "top_cover - nắp trên (1/2)", "PETG", 2, "trước/sau giống nhau"),
    ("TD-B06", "base", "head", "head - đầu", "PETG", 1, "cảm biến: xem CAD_AUDIT §5"),
    ("TD-B07", "base", "tail", "tail - đuôi", "PETG", 1, ""),
    ("TD-B08", "base", "deck_lower", "deck_lower - sàn mạch dưới", "PETG", 1, "trụ đỡ sàn trên in liền"),
    ("TD-B09", "base", "deck_upper", "deck_upper - sàn mạch trên", "PETG", 1, "lỗ SZBK07: ĐO LẠI module thật"),
    ("TD-B10", "base", "standoff_M2_5_h5", "standoff M2.5 h5", "PETG", 8, "có thể thay trụ nylon M2.5x5"),
    ("TD-L01", "FL_shoulder", "shoulder_bracket", "shoulder_bracket - giá vai (FL = RR xoay 180°)", "PETG", 2, "FR/RL: bản đối xứng gương"),
] + ([
    ("TD-L02", "FL_thigh", "femur_half_inner", "femur_half_inner - nửa đùi trong (chân trái)", "PETG", 2, "chân phải: đối xứng gương"),
    ("TD-L03", "FL_thigh", "femur_half_outer", "femur_half_outer - nửa đùi ngoài (chân trái)", "PETG", 2, "chân phải: đối xứng gương"),
    ("TD-L04", "FL_calf", "calf_link", "calf_link - cẳng chân (chân trái)", "PETG", 2, "chân phải: đối xứng gương"),
    ("TD-L05", "FL_calf", "foot_pad_TPU", "foot_pad - đệm chân", "TPU 95A", 4, "in TPU 20-25 mm/s"),
] if VER != "v2_3" else [
    ("TD-L02", "FL_thigh", "femur_v23_inner", "femur_v23_inner - nửa đùi trong, chứa servo gối (chân trái)", "PETG", 2, "chân phải: đối xứng gương; in nằm, mặt tách xuống bàn"),
    ("TD-L03", "FL_thigh", "femur_v23_outer", "femur_v23_outer - nửa đùi ngoài (chân trái)", "PETG", 2, "chân phải: đối xứng gương"),
    ("TD-L04", "FL_calf", "calf_v23", "calf_v23 - cẳng cong 12 mm (chân trái)", "PETG", 2, "chân phải: đối xứng gương; insert M3 tại lỗ chốt"),
    ("TD-L05", "FL_calf", "foot_paw_TPU_dog", "foot_paw - bàn chân TPU dạng ủng, đế lăn R25 có rãnh (D-054)", "TPU 95A (85A bám hơn)", 4, "in úp miệng xuống bàn; M3x18 + nylock"),
    ("TD-L06", "FL_thigh", "knee_crank_plate_Al_2.5", "knee_crank_plate - tay quay gối r 22, bắt 4 vít M3 lên horn đĩa 25T", "Al 6061 tấm 2.5 (cắt laser)", 4, "4 lỗ M3 vòng r 9 - ĐO horn thật trước khi cắt"),
    ("TD-L07", "FL_thigh", "knee_link_rod_Al_6x2.5", "knee_link_rod - thanh đẩy gối 62 mm", "Al 6061 6x2.5 (cắt laser/CNC)", 4, "2 lỗ Ø4.1 H8, tâm cách 62.0"),
])
PARTS = [(c, comp, MANIFEST[(comp, body)]["volume_mm3"], name, mat, q, MANIFEST[(comp, body)]["mass_g"], note)
         for (c, comp, body, name, mat, q, note) in _P]
BODY = {c: body for (c, comp, body, *_r) in _P}
VIEWS = {  # tên, gốc nhìn, hướng lên, (trục ngang, trục dọc) trong toạ độ chi tiết
    "Hình chiếu đứng (nhìn từ -Y)": ((0, -2000, 0), (0, 0, 1), (0, 2)),
    "Hình chiếu bằng (nhìn từ +Z)": ((0, 0, 2000), (0, 1, 0), (0, 1)),
    "Hình chiếu cạnh (nhìn từ +X)": ((2000, 0, 0), (0, 0, 1), (1, 2)),
}


def solids_by_volume(step_name, cache={}):
    if step_name not in cache:
        cache[step_name] = import_step(str(STEP / f"{step_name}.step")).solids()
    return cache[step_name]


def find_solid(step_name, vol, body=None):
    sols = solids_by_volume(step_name)
    best = min(sols, key=lambda s: abs(s.volume - vol))
    if abs(best.volume - vol) > 0.01 * vol + 1:
        # v2.3: mặt spline (đùi/cẳng vẽ bằng spline) làm OpenCascade tính thể tích lệch tới 30 % dù solid hợp lệ
        # và hộp bao trùng Fusion -> nhận diện bằng hộp bao của STL cùng body (cad/<ver>/linkage_check_stl/)
        stl = CAD_DIR / "linkage_check_stl" / f"{step_name}__{body}.stl"
        if body and stl.exists():
            import trimesh
            lo, hi = trimesh.load(str(stl)).bounds
            def err(s):
                bb = s.bounding_box()
                return float(np.abs(np.array([bb.min.X, bb.min.Y, bb.min.Z, bb.max.X, bb.max.Y, bb.max.Z]) - np.r_[lo, hi]).max())
            cand = min(sols, key=err)
            if err(cand) < 0.5:
                print(f"  ({body}: thể tích STEP {cand.volume:.0f} ≠ Fusion {vol:.0f} mm3 -> nhận theo hộp bao, lệch {err(cand):.2f} mm)")
                return cand
        raise RuntimeError(f"không tìm thấy solid thể tích {vol} trong {step_name}.step (gần nhất {best.volume:.1f})")
    return best


def edges_2d(edges, n=24):
    out = []
    for e in edges:
        k = 2 if e.geom_type == GeomType.LINE else n
        pts = np.array([[p.X, p.Y] for p in e.positions(np.linspace(0, 1, k))])
        out.append(pts)
    return out


def _v(v):
    return np.array([v.X, v.Y, v.Z], float)


def holes(solid):
    """Lỗ = mặt trụ lõm (pháp tuyến hướng vào trục). Trả list dict, gom theo (đường kính, trục, tâm)."""
    res = []
    for f in solid.faces():
        if f.geom_type != GeomType.CYLINDER:
            continue
        r = f.radius
        if r > 9.0:          # bỏ bo góc lớn / mặt trụ ngoài lớn
            continue
        ax = _v(f.axis_of_rotation.direction)
        c0 = _v(f.axis_of_rotation.position)
        mid = f.center()
        n = _v(f.normal_at(mid))
        radial = _v(mid) - c0
        radial -= ax * radial.dot(ax)
        if np.linalg.norm(radial) < 1e-6 or n.dot(radial) > 0:   # mặt lồi (trụ ngoài) -> không phải lỗ
            continue
        # chỉ nhận mặt trụ kín (>= ~300°) để bỏ các góc bo lõm
        bb = f.bounding_box()
        ext = np.array([bb.size.X, bb.size.Y, bb.size.Z])
        perp = [i for i in range(3) if abs(ax[i]) < 0.5]
        if any(ext[i] < 1.9 * r for i in perp):
            continue
        t = np.array([(_v(v) - c0).dot(ax) for v in f.vertices()]) if f.vertices() else np.array([0.0])
        ctr = c0 + ax * (t.min() + t.max()) / 2
        res.append(dict(d=2 * r, ax=ax, c=ctr, depth=float(t.max() - t.min())))
    # gộp trùng (mặt trụ bị chia đôi)
    merged = []
    for h in res:
        if any(abs(h["d"] - m["d"]) < 0.05 and np.linalg.norm(h["c"] - m["c"]) < 0.5 for m in merged):
            continue
        merged.append(h)
    merged.sort(key=lambda h: (-h["d"], *np.round(h["c"], 1)))
    return merged


def axis_name(ax):
    i = int(np.argmax(np.abs(ax)))
    return "XYZ"[i] if abs(ax[i]) > 0.999 else "nghiêng"


def title_block(fig, code, name, mat, qty, mass, note, page, npages, scale_txt):
    ax = fig.add_axes([0.55, 0.02, 0.43, 0.15])
    ax.set_xlim(0, 100); ax.set_ylim(0, 30); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 100, 30, fill=False, lw=1.5))
    for y in (6, 12, 18, 24):
        ax.plot([0, 100], [y, y], "k", lw=0.6)
    ax.plot([60, 60], [0, 24], "k", lw=0.6)
    rows = [("Chi tiết", f"{code}  {name}"), ("Vật liệu / SL", f"{mat}  /  {qty}"),
            ("Khối lượng CAD", f"{mass:g} g (mật độ FDM ước tính)"), ("Tỉ lệ / đơn vị", scale_txt + " / mm"),
            ("Ghi chú", note or "-")]
    for i, (k, v) in enumerate(rows):
        y = 27 - 6 * i
        ax.text(1, y - 1.5, k, fontsize=7, color="0.35")
        ax.text(12, y - 1.5, v, fontsize=8)
    ax.text(61, 21 - 1.5, "Đồ án TTCS - Chó robot 4 chân " + ("TNQ-12" if NEW else "ThangDog"), fontsize=7)
    ax.text(61, 15 - 1.5, "Thiết kế: Tống Mạnh Thắng - CĐT K23A ICTU", fontsize=7)
    ax.text(61, 9 - 1.5, f"CAD v{VERD} - {DATE} - trang {page}/{npages}", fontsize=7)
    ax.text(61, 3 - 1.5, "Dung sai chung FDM ±0.2; lỗ chốt/ổ: doa", fontsize=7)


def draw_views(fig, solid, hole_list):
    bb = solid.bounding_box()
    mn = np.array([bb.min.X, bb.min.Y, bb.min.Z]); size = np.array([bb.size.X, bb.size.Y, bb.size.Z])
    axes_pos = {"Hình chiếu đứng (nhìn từ -Y)": [0.03, 0.42, 0.45, 0.52],
                "Hình chiếu bằng (nhìn từ +Z)": [0.03, 0.03, 0.45, 0.37],
                "Hình chiếu cạnh (nhìn từ +X)": [0.50, 0.42, 0.25, 0.52]}
    c = solid.center()
    for title, (orig, up, (ih, iv)) in VIEWS.items():
        o = (c.X + orig[0], c.Y + orig[1], c.Z + orig[2])
        vis, hid = solid.project_to_viewport(o, viewport_up=up, look_at=(c.X, c.Y, c.Z))
        ax = fig.add_axes(axes_pos[title]); ax.set_aspect("equal"); ax.axis("off")
        P = edges_2d(vis); H = edges_2d(hid)
        allp = np.vstack(P) if P else np.zeros((1, 2))
        x0, y0 = allp.min(0); x1, y1 = allp.max(0)
        for p in H:
            ax.plot(p[:, 0], p[:, 1], color="0.55", lw=0.4, ls=(0, (3, 2)))
        for p in P:
            ax.plot(p[:, 0], p[:, 1], "k", lw=0.8)
        w, h = x1 - x0, y1 - y0
        pad = 0.12 * max(w, h) + 6
        ax.annotate("", (x0, y0 - pad * 0.5), (x1, y0 - pad * 0.5), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text((x0 + x1) / 2, y0 - pad * 0.5 - 0.02 * max(w, h) - 1, f"{size[ih]:.1f}", ha="center", va="top", fontsize=8)
        ax.annotate("", (x1 + pad * 0.5, y0), (x1 + pad * 0.5, y1), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text(x1 + pad * 0.5 + 0.02 * max(w, h) + 1, (y0 + y1) / 2, f"{size[iv]:.1f}", va="center", rotation=90, fontsize=8)
        for k, hh in enumerate(hole_list, 1):        # đánh số lỗ vuông góc với mặt phẳng hình chiếu
            iax = int(np.argmax(np.abs(hh["ax"])))
            if iax in (ih, iv) or abs(hh["ax"][iax]) < 0.999:
                continue
            u, v = hh["c"][ih], hh["c"][iv]
            ax.text(u, v, str(k), fontsize=5.5, color="tab:red", ha="center", va="center")
        ax.set_xlim(x0 - pad, x1 + pad * 1.4); ax.set_ylim(y0 - pad * 1.2, y1 + pad * 0.6)
        ax.set_title(title, fontsize=8, loc="left")
    return mn, size


def hole_table(fig, hole_list, mn):
    ax = fig.add_axes([0.77, 0.20, 0.22, 0.76]); ax.axis("off")
    ax.text(0, 1.0, "BẢNG LỖ (gốc = góc min của khối bao)", fontsize=8, weight="bold", va="top")
    hdr = f"{'#':>2} {'Ø':>5} {'trục':>4} {'X':>6} {'Y':>6} {'Z':>6} {'sâu':>5}"
    ax.text(0, 0.97, hdr, fontsize=6.5, family="monospace", va="top")
    rows = hole_list[:60]
    for i, h in enumerate(rows, 1):
        p = h["c"] - mn
        ax.text(0, 0.97 - 0.0155 * i, f"{i:>2} {h['d']:5.2f} {axis_name(h['ax']):>4} {p[0]:6.1f} {p[1]:6.1f} {p[2]:6.1f} {h['depth']:5.1f}",
                fontsize=6.2, family="monospace", va="top")
    if len(hole_list) > 60:
        ax.text(0, 0.97 - 0.0155 * 61, f"... và {len(hole_list) - 60} lỗ khác (xem STEP)", fontsize=6.2, va="top")
    cnt = defaultdict(int)
    for h in hole_list:
        cnt[round(h["d"], 1)] += 1
    legend = {3.2: "M3 lọt / bắt đai ốc", 3.4: "M3 lọt (nắp, keel)", 4.0: "insert ren nóng M3", 2.7: "M2.5 lọt",
              5.2: "bu lông M5 trục abad", 4.9: "chốt Ø5 ép (doa)", 5.0: "Ø5", 6.0: "lỗ bậc đầu M3 (v2.3 đùi: lỗ lọt trục gối Ø5)", 16.1: "ổ 625ZZ (ép nhẹ)", 16.0: "ổ 625ZZ gối (ép nhẹ, v2.3)", 4.1: "chốt vai Ø4 (H8)", 5.1: "trục gối Ø5",
              12.0: "cửa sổ đai ốc M5", 7.0: "lỗ vít tâm horn", 10.0: "lỗ thoát vòng trong ổ"}
    y = 0.97 - 0.0155 * (min(len(rows), 61) + 2)
    ax.text(0, y, "Tổng hợp:", fontsize=7, weight="bold", va="top")
    for i, (d, n) in enumerate(sorted(cnt.items())):
        ax.text(0, y - 0.016 * (i + 1), f"Ø{d:g} x {n}  {legend.get(d, '')}", fontsize=6.5, va="top")


def assembly_page(pdf, npages):
    fig = plt.figure(figsize=(16.54, 11.69))
    parts = []
    for f in sorted(STEP.glob("*.step")):
        parts.append(f.stem)
    fig.text(0.03, 0.96, f"BẢN VẼ LẮP TỔNG - {'TNQ-12' if NEW else 'ThangDog'} CAD v{VERD} (tư thế đứng, " + ("sàn = Z -3 do đệm R15)" if VER == "v2_3" else "sàn = Z 0)"), fontsize=14, weight="bold")
    asm = CAD_DIR / f"{PREFIX}_{VER}_assembly.step"
    imgs = [CAD_DIR / "images" / f"{PREFIX}_{VER}_{v}.png" for v in ("iso", "front", "left", "top")]
    if _os.environ.get("TD_ASM_HLR", "0" if VER == "v2_3" else "1") == "0" and all(i.exists() for i in imgs):
        # v2.3: 207 body (điện tử chi tiết, đệm cầu) làm HLR lắp tổng chạy > 45 phút -> dùng ảnh chụp Fusion (cùng mô hình, tư thế đứng)
        for k, (im, t) in enumerate(zip(imgs, ("Phối cảnh", "Nhìn từ trước (+X)", "Nhìn từ bên trái (+Y)", "Nhìn từ trên (+Z)"))):
            ax = fig.add_axes([0.02 + 0.375 * (k % 2), 0.53 - 0.40 * (k // 2), 0.37, 0.39]); ax.axis("off")
            ax.imshow(plt.imread(str(im))); ax.set_title(t + " - ảnh Fusion", fontsize=8)
    elif asm.exists():
        comp = Compound(import_step(str(asm)).solids())
        draw_views(fig, comp, [])
    title_block(fig, "TD-ASM", "Lắp tổng 13 link / 12 khớp", "nhiều", 1, round(sum(m["mass_g"] for m in MANIFEST.values())), "tổng CAD; +0.12 kg dây/vít", 1, npages, "tự co giãn")
    ax = fig.add_axes([0.77, 0.20, 0.22, 0.76]); ax.axis("off")
    ax.text(0, 1.0, "BẢNG KÊ CHI TIẾT CHẾ TẠO", fontsize=8, weight="bold", va="top")
    for i, p in enumerate(PARTS, 1):
        ax.text(0, 0.97 - 0.028 * i, f"{p[0]}  {p[3][:44]}\n      {p[4]}, SL {p[5]}, {p[6]:g} g", fontsize=6.3, va="top")
    ax.text(0, 0.97 - 0.028 * (len(PARTS) + 1.5),
            ("Mua sẵn: 12 servo 25 kg (DS3225-class), 8 horn nhôm 25T + 4 horn tròn 25T (gối),\n16 ổ 625ZZ, 4 bu lông M5x20 + 4 đai ốc M5 nylock,\n"
             "4 chốt Ø5x14, 4 bu lông vai ISO 7379 Ø5 (trục gối), 8 bu lông vai Ø4-M3 (chốt thanh đẩy),\n"
             "4 bu lông M3x20 + đai ốc nylock (chân), insert M3, vít M3/M2.5 - xem v2_3_2026-12-16/CAD_AUDIT_v2_3.md" if VER == "v2_3" else
             "Mua sẵn: 12 servo 25 kg (DS3225-class), 12 horn nhôm 25T,\n8 ổ 625ZZ, 4 bu lông M5x20 + 4 đai ốc M5 nylock,\n"
             "4 chốt Ø5x14, 4 bu lông M3x25 + đai ốc nylock (chân),\n~78 insert M3, vít M3/M2.5 - xem 02_DESIGN/CAD_AUDIT_v2_2.md"),
            fontsize=6.3, va="top")
    pdf.savefig(fig); plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{PREFIX}_{VER}_ban_ve_chi_tiet.pdf"
    npages = len(PARTS) + 1
    summary = []
    with PdfPages(out) as pdf:
        assembly_page(pdf, npages)
        for k, (code, step, vol, name, mat, qty, mass, note) in enumerate(PARTS, 2):
            s = find_solid(step, vol, BODY[code])
            hl = holes(s)
            fig = plt.figure(figsize=(16.54, 11.69))
            fig.text(0.03, 0.96, f"{code} - {name}", fontsize=14, weight="bold")
            mn, size = draw_views(fig, s, hl)
            hole_table(fig, hl, mn)
            title_block(fig, code, name.split(" - ")[0], mat, qty, mass, note, k, npages, "tự co giãn theo khổ A3")
            pdf.savefig(fig); plt.close(fig)
            summary.append((code, name, size.round(1).tolist(), len(hl)))
            print(f"{code}: bao {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, {len(hl)} lỗ", flush=True)
    print("->", out)
    return summary


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
