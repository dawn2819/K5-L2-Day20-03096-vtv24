"""Cắt 20 frame/clip từ raw/ theo sources.csv bằng ffmpeg và tạo contact_sheet.jpg bằng Pillow.

Dùng cho Task 0 & nộp kèm trong code/ (mục 11 Lab Day 20).

Ví dụ:
  # Chỉ tạo lại contact sheet từ thư mục frames/ đã có:
  python code/make_clips.py --frames ../frames --contact-sheet ../contact_sheet_check.jpg --only-contact-sheet

  # Cắt clip từ raw/ + tạo contact sheet:
  python code/make_clips.py --sources ../sources.csv --raw ../raw --frames ../frames --team vtv24
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
from pathlib import Path
from typing import List

from PIL import Image, ImageDraw


def extract_clip(
    video_path: Path,
    start_time: str,
    out_dir: Path,
    team: str,
    clip_id: str,
    fps: int = 5,
    n_frames: int = 20,
    width: int = 1280,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    pattern = str(out_dir / f"{team}_{clip_id}_%03d.jpg")
    cmd = [
        "ffmpeg",
        "-y",
        "-ss",
        start_time,
        "-i",
        str(video_path),
        "-vf",
        f"fps={fps},scale={width}:-2",
        "-frames:v",
        str(n_frames),
        "-q:v",
        "2",
        pattern,
    ]
    subprocess.run(cmd, check=True)


def make_contact_sheet(
    frames_dir: Path,
    out_path: Path,
    cols: int = 5,
    thumb_w: int = 256,
    thumb_h: int = 144,
) -> None:
    """Ghép ảnh tổng quan: mỗi clip lấy `cols` frame cách đều trên 1 hàng."""
    clip_dirs = sorted(p for p in frames_dir.iterdir() if p.is_dir())
    if not clip_dirs:
        raise RuntimeError(f"Không có thư mục clip trong {frames_dir}")

    rows = len(clip_dirs)
    canvas = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (20, 20, 20))
    draw = ImageDraw.Draw(canvas)

    for r_idx, cdir in enumerate(clip_dirs):
        jpgs: List[Path] = sorted(cdir.glob("*.jpg"))
        if not jpgs:
            continue
        indices = [
            min(len(jpgs) - 1, round(i * (len(jpgs) - 1) / max(1, cols - 1)))
            for i in range(cols)
        ]
        for c_idx, f_idx in enumerate(indices):
            with Image.open(jpgs[f_idx]) as im:
                thumb = im.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            x0, y0 = c_idx * thumb_w, r_idx * thumb_h
            canvas.paste(thumb, (x0, y0))
            draw.rectangle([x0 + 2, y0 + 2, x0 + 58, y0 + 18], fill=(0, 0, 0))
            draw.text((x0 + 6, y0 + 4), f"{cdir.name} f{f_idx:02d}", fill=(255, 230, 0))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, quality=90)
    print(f"[OK] Đã tạo contact sheet ({rows}x{cols}) -> {out_path}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sources", type=Path, default=Path("../sources.csv"))
    ap.add_argument("--raw", type=Path, default=Path("../raw"))
    ap.add_argument("--frames", type=Path, default=Path("../frames"))
    ap.add_argument("--team", default="vtv24")
    ap.add_argument("--contact-sheet", type=Path, default=Path("../contact_sheet.jpg"))
    ap.add_argument("--only-contact-sheet", action="store_true")
    args = ap.parse_args()

    if not args.only_contact_sheet:
        with args.sources.open("r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                cid = row["clip_id"].strip()
                vfile = args.raw / row["video_file"].strip()
                stime = row["start_time"].strip()
                if not vfile.exists():
                    print(f"[SKIP] Không thấy video gốc {vfile}", file=sys.stderr)
                    continue
                extract_clip(vfile, stime, args.frames / cid, args.team, cid)

    make_contact_sheet(args.frames, args.contact_sheet)
    return 0


if __name__ == "__main__":
    sys.exit(main())
