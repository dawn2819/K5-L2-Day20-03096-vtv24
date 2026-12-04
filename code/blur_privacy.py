"""Làm mờ tự động mặt người và vùng biển số xe cho ảnh bằng chứng (QCD-26).

Dùng model cục bộ `yolo26s.pt` (COCO: person, car, motorcycle, bus, truck) — tuyệt đối không tải thêm model.
  - person -> làm mờ 38% phần trên (đầu/mặt)
  - car/motorcycle/bus/truck -> làm mờ 45% phần dưới ở giữa (vùng biển số trước/sau)
  - Hỗ trợ thêm --extra-box x1,y1,x2,y2 (có thể truyền nhiều lần) để che thêm GPS hoặc biển số nhỏ.

Ví dụ:
  python code/blur_privacy.py --input ../frames/c01/teamA_c01_001.jpg --out reports/evidence/c01_f00_blur.jpg
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np

DEFAULT_YOLO_WEIGHTS = Path(r"D:\VinAI\day08\models\yolo26s.pt")


def blur_region(img: np.ndarray, x1: int, y1: int, x2: int, y2: int) -> None:
    h, w = img.shape[:2]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w, x2), min(h, y2)
    if x2 - x1 < 4 or y2 - y1 < 4:
        return
    roi = img[y1:y2, x1:x2]
    k = max(15, ((min(x2 - x1, y2 - y1) // 2) | 1))
    k = min(k, 71)
    img[y1:y2, x1:x2] = cv2.GaussianBlur(roi, (k, k), 0)


def parse_extra_boxes(raw_boxes: List[str]) -> List[Tuple[int, int, int, int]]:
    out = []
    for item in raw_boxes:
        parts = [int(float(v.strip())) for v in item.split(",")]
        if len(parts) != 4:
            raise ValueError(f"Sai định dạng --extra-box '{item}', cần x1,y1,x2,y2")
        out.append((parts[0], parts[1], parts[2], parts[3]))
    return out


def blur_image(
    img_path: Path,
    out_path: Path,
    weights: Path,
    conf: float = 0.25,
    extra_boxes: List[Tuple[int, int, int, int]] | None = None,
) -> Tuple[int, int]:
    if not weights.exists():
        raise FileNotFoundError(f"Không tìm thấy model cục bộ: {weights} (không tự tải về).")
    os.environ.setdefault("YOLO_CONFIG_DIR", str(Path(tempfile.gettempdir()) / "yolo_cfg_day20"))
    import torch
    from ultralytics import YOLO

    device = "0" if torch.cuda.is_available() else "cpu"
    model = YOLO(str(weights))
    img = cv2.imread(str(img_path))
    if img is None:
        raise RuntimeError(f"Không đọc được ảnh: {img_path}")

    res = model.predict(img, conf=conf, imgsz=1280, device=device, verbose=False)[0]
    n_faces = 0
    n_plates = 0

    for box in res.boxes:
        cls_name = res.names[int(box.cls)]
        x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]
        bw, bh = x2 - x1, y2 - y1
        if cls_name == "person":
            blur_region(img, int(x1 + 0.1 * bw), int(y1), int(x2 - 0.1 * bw), int(y1 + 0.38 * bh))
            n_faces += 1
        elif cls_name in ("car", "bus", "truck"):
            blur_region(img, int(x1 + 0.12 * bw), int(y1 + 0.36 * bh), int(x2 - 0.12 * bw), int(y2))
            n_plates += 1
        elif cls_name == "motorcycle":
            blur_region(img, int(x1 + 0.12 * bw), int(y1 + 0.45 * bh), int(x2 - 0.12 * bw), int(y2))
            n_plates += 1

    for bx in extra_boxes or []:
        blur_region(img, *bx)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), img, [int(cv2.IMWRITE_JPEG_QUALITY), 92])
    return n_faces, n_plates


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", type=Path, required=True, help="Ảnh đầu vào (.jpg/.png)")
    ap.add_argument("--out", type=Path, required=True, help="Ảnh đầu ra đã làm mờ")
    ap.add_argument("--weights", type=Path, default=DEFAULT_YOLO_WEIGHTS)
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--extra-box", action="append", default=[], help="Vùng làm mờ thêm: x1,y1,x2,y2")
    args = ap.parse_args()

    extra = parse_extra_boxes(args.extra_box)
    n_faces, n_plates = blur_image(args.input, args.out, args.weights, args.conf, extra)
    print(f"[OK] Đã làm mờ {n_faces} vùng mặt + {n_plates} vùng biển số (+{len(extra)} vùng tay) -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
