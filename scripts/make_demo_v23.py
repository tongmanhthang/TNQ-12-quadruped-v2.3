"""Video demo 60–90 s cho TTCS (17/12/2026): ghép các video 10 s đã có, thêm chú thích tiếng Việt.

  python scripts/make_demo_v23.py   -> results/v2_3/video/demo_ttcs_v23.mp4
Chỉ ghép video mô phỏng đã sinh từ evaluate.py; không tạo số liệu mới. Clip nào thiếu thì bỏ qua.
"""
from __future__ import annotations

import json
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "results" / "v2_3" / "video"
VO = ROOT / "results" / "v2_3opt" / "video"
OUT = V / "demo_ttcs_v23.mp4"
W, H, FPS = 960, 720, 25
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)


def card(lines, sec=4):
    im = Image.new("RGB", (W, H), (25, 25, 25))
    d = ImageDraw.Draw(im)
    y = H // 2 - 40 * len(lines) // 2
    for i, t in enumerate(lines):
        f = font(34 if i == 0 else 24, bold=(i == 0))
        w = d.textlength(t, font=f)
        d.text(((W - w) / 2, y), t, fill=(240, 240, 240), font=f)
        y += 56 if i == 0 else 38
    a = np.asarray(im)
    return [a] * int(sec * FPS)


def clip(path, top, bottom):
    frames = []
    for fr in imageio.get_reader(path):
        im = Image.fromarray(fr).resize((W, H))
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 0, W, 50], fill=(0, 0, 0, 170))
        d.text((14, 11), top, fill=(255, 255, 255), font=font(24, True))
        d.rectangle([0, H - 44, W, H], fill=(0, 0, 0, 150))
        d.text((14, H - 36), bottom, fill=(230, 230, 230), font=font(19))
        frames.append(np.asarray(im))
    return frames


def main():
    pick = None
    sj = ROOT / "results" / "v2_3opt" / "eval" / "selection.json"
    if sj.exists():
        pick = json.loads(sj.read_text(encoding="utf-8")).get("picked")
    sel_video = None
    if pick and pick.startswith("dr_s"):
        s, tag = pick[4], pick.split("_")[-1]
        run = f"ttcs_residual_dr_s{s}_v23" + ("opt" if tag == "6M" else "")
        for d in (VO, V):
            c = d / f"{run}_vx0.15.mp4"
            if c.exists():
                sel_video = (c, f"Policy đi thẳng đã chọn (DR, seed {s}, {tag} bước) — 0.15 m/s")
                break
    clips = [
        (V / "gait_v23_vx0.15.mp4", "Dáng đi gốc (trot giải tích) — lệnh 0.15 m/s", "Chưa có học tăng cường: robot đi lệch hướng, servo bão hoà nhiều"),
        sel_video and (sel_video[0], sel_video[1], "PPO residual có DR (khối lượng, ma sát, tải, đẩy, nhiễu, trễ ngẫu nhiên)"),
        (VO / "ttcs_residual_dr_s0_v23opt_vx0.15.mp4", "Huấn luyện tiếp lên 6 triệu bước (DR, seed 0) — 0.15 m/s", "Servo ít chạm giới hạn mô-men hơn bản 3 triệu bước"),
        (V / "ttcs_residual_nodr_s2_v23_vx0.15.mp4", "PPO residual không DR — 0.15 m/s", "Huấn luyện trên mô hình danh nghĩa, 3 triệu bước"),
        (VO / "ttcs_leikarew_dr_s0_v23opt_vx0.15.mp4", "Cùng robot, hàm thưởng GỐC của ví dụ Leika", "Đi đạt chuẩn nhưng servo chạm giới hạn gấp ~3 lần hàm thưởng đã chỉnh"),
        (V / "ttcs_omni_dr_s0_v23_vx0.10_vy0.05.mp4", "Policy đa hướng — tiến 0.10 + sang trái 0.05 m/s", "Có DR; đi ngang giới hạn 0.05 m/s do khớp abad"),
    ]
    frames = card(["Robot bốn chân TNQ-12", "Mô phỏng MuJoCo — CAD v2.3, 12 servo 25 kg·cm",
                   "Học tăng cường PPO (residual) trên nền phẳng"], 4)
    n = 0
    for c in clips:
        if not c or not Path(c[0]).exists():
            print("bỏ qua clip:", c and c[0])
            continue
        frames += clip(c[0], c[1], c[2]); n += 1
    frames += card(["Lưu ý", "Mọi hình ảnh là mô phỏng, chưa phải robot thật",
                    "Mô hình servo dùng thông số ước tính (chưa đo servo thật)",
                    "Video gối vòng kín: có tay quay và thanh đẩy (D-060)"], 5)
    imageio.mimsave(OUT, frames, fps=FPS, macro_block_size=8)
    print(f"-> {OUT} ({len(frames) / FPS:.0f} s, {n} clip)")


if __name__ == "__main__":
    main()
