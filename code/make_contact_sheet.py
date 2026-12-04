"""Build contact_sheet.jpg overview (10 clips) and optional 5x4 per-clip sheet."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

SAMPLE_INDICES = ("001", "005", "010", "015", "020")


def draw_tile(canvas: Image.Image, draw: ImageDraw.ImageDraw, img_path: Path, x: int, y: int, w: int, h: int, label: str) -> None:
    """Paste resized frame and draw high-contrast corner label."""
    with Image.open(img_path) as im:
        tile = im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    canvas.paste(tile, (x, y))
    draw.rectangle([x + 4, y + 4, x + 135, y + 24], fill=(0, 0, 0))
    draw.text((x + 8, y + 7), label, fill=(255, 255, 0))


def build_overview(frames_dir: Path, out_path: Path, tile_w: int = 320, tile_h: int = 180) -> None:
    """Generate a 10x5 contact sheet sampling f001, f005, f010, f015, f020 for c01..c10."""
    clips = [f"c{i:02d}" for i in range(1, 11)]
    sheet = Image.new("RGB", (tile_w * len(SAMPLE_INDICES), tile_h * len(clips)), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)

    for row, cid in enumerate(clips):
        clip_dir = frames_dir / cid
        for col, idx in enumerate(SAMPLE_INDICES):
            matches = sorted(clip_dir.glob(f"*_{cid}_{idx}.jpg"))
            if not matches:
                continue
            draw_tile(sheet, draw, matches[0], col * tile_w, row * tile_h, tile_w, tile_h, f"{cid} f{idx}")

    sheet.save(out_path, quality=88)
    print(f"Saved overview contact sheet: {out_path} ({sheet.size[0]}x{sheet.size[1]})")


def build_clip_grid(frames_dir: Path, cid: str, out_path: Path, tile_w: int = 320, tile_h: int = 180) -> None:
    """Generate a 5x4 grid with all 20 frames of a single clip."""
    jpgs = sorted((frames_dir / cid).glob("*.jpg"))
    cols, rows = 5, 4
    sheet = Image.new("RGB", (tile_w * cols, tile_h * rows), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(jpgs[:20]):
        r, c = divmod(idx, cols)
        frame_num = p.stem.rsplit("_", 1)[-1]
        draw_tile(sheet, draw, p, c * tile_w, r * tile_h, tile_w, tile_h, f"{cid} f{frame_num}")

    sheet.save(out_path, quality=88)
    print(f"Saved {cid} 5x4 sheet: {out_path} ({sheet.size[0]}x{sheet.size[1]})")


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clip", help="Optional single clip ID (e.g. c01) for 5x4 grid")
    parser.add_argument("--out", help="Output image path")
    args = parser.parse_args()

    frames_dir = root / "frames"
    if args.clip:
        out = Path(args.out) if args.out else root / f"contact_sheet_{args.clip}.jpg"
        build_clip_grid(frames_dir, args.clip, out)
    else:
        out = Path(args.out) if args.out else root / "contact_sheet.jpg"
        build_overview(frames_dir, out)


if __name__ == "__main__":
    main()
