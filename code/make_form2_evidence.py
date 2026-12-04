"""Generate privacy-blurred evidence overlays (QCD-26) comparing B (ann2) vs C (ann3)."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from prelabel_c import run_yolov8  # noqa: E402

DEFAULT_YOLO = Path(
    r"C:\Users\vud20\.gemini\antigravity\brain\0e62b995-876b-4783-985c-e6031e526083\scratch\models\yolov8n.onnx"
)

# Extra fallback boxes to guarantee edge-of-frame plates and faces are fully blurred.
EXTRA_PRIVACY_BOXES: dict[tuple[str, int], list[tuple[int, int, int, int]]] = {
    ("c01", 0): [
        (0, 310, 175, 535),      # left scooter riders
        (395, 550, 515, 620),    # KIA rear plate
        (600, 455, 690, 520),    # black SUV rear plate
        (780, 500, 865, 565),    # motorbike & bus rear area
        (985, 420, 1140, 580),   # right riders
        (1175, 560, 1280, 680),  # far-right scooter plate
    ],
    ("c02", 0): [
        (0, 355, 130, 490),      # left blue-jacket rider face
        (205, 450, 260, 505),    # sitting guard head on sidewalk
        (730, 425, 810, 605),    # center motorbike rider & plate
        (820, 455, 1280, 655),   # right parked motorbikes plates
    ],
}


def blur_roi(img: np.ndarray, x1: int, y1: int, x2: int, y2: int) -> None:
    """Apply strong Gaussian blur to a clamped pixel rectangle in-place."""
    h, w = img.shape[:2]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w, x2), min(h, y2)
    if x2 - x1 < 4 or y2 - y1 < 4:
        return
    roi = img[y1:y2, x1:x2]
    k = max(21, ((min(x2 - x1, y2 - y1) // 2) | 1))
    k = min(k, 81)
    img[y1:y2, x1:x2] = cv2.GaussianBlur(roi, (k, k), 0)


def blur_privacy_frame(
    img: np.ndarray,
    sess: ort.InferenceSession,
    extra_boxes: list[tuple[int, int, int, int]] | None = None,
    conf: float = 0.20,
) -> np.ndarray:
    """Blur all YOLO-detected person heads and vehicle plate regions plus extra boxes."""
    out = img.copy()
    for cls_id, _, (x1, y1, x2, y2) in run_yolov8(sess, out, conf_thresh=conf):
        bw, bh = x2 - x1, y2 - y1
        if cls_id == 0:  # person
            blur_roi(out, int(x1 - 0.05 * bw), int(y1), int(x2 + 0.05 * bw), int(y1 + 0.45 * bh))
        elif cls_id in (2, 5, 7):  # car, bus, truck
            blur_roi(out, int(x1 + 0.08 * bw), int(y1 + 0.35 * bh), int(x2 - 0.08 * bw), int(y2))
        elif cls_id == 3:  # motorcycle
            blur_roi(out, int(x1 + 0.05 * bw), int(y1 + 0.40 * bh), int(x2 - 0.05 * bw), int(y2))
    for bx in extra_boxes or []:
        blur_roi(out, *bx)
    return out


def parse_points(raw: str) -> np.ndarray:
    """Convert CVAT 'x,y;...' string into int32 point array."""
    pts = [tuple(map(float, p.split(","))) for p in raw.split(";") if p.strip()]
    return np.array(pts, dtype=np.int32)


def draw_frame_tracks(img: np.ndarray, xml_path: Path, frame_idx: int, header: str) -> np.ndarray:
    """Overlay road annotations from CVAT XML onto an already privacy-blurred frame."""
    canvas = img.copy()
    root = ET.parse(xml_path).getroot()
    overlay = canvas.copy()

    for tr in root.findall("track"):
        lb = tr.attrib["label"]
        for sh in tr:
            if int(sh.attrib.get("frame", -1)) != frame_idx:
                continue
            if sh.attrib.get("outside") == "1":
                continue
            if sh.tag == "polygon" and lb == "drivable":
                pts = parse_points(sh.attrib["points"])
                cv2.fillPoly(overlay, [pts], (0, 210, 120))
                cv2.polylines(canvas, [pts], True, (0, 255, 140), 3)
            elif sh.tag == "polyline":
                pts = parse_points(sh.attrib["points"])
                color = (0, 220, 255) if lb == "lane" else (255, 170, 0)
                cv2.polylines(canvas, [pts], False, color, 3)

    cv2.addWeighted(overlay, 0.25, canvas, 0.75, 0, canvas)
    cv2.rectangle(canvas, (0, 0), (canvas.shape[1], 48), (15, 23, 42), -1)
    cv2.putText(canvas, header, (18, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    return canvas


def build_pair_image(
    cid: str,
    frame_idx: int,
    raw_frame: Path,
    xml_b: Path,
    xml_c: Path,
    out_path: Path,
    sess: ort.InferenceSession,
    title_suffix: str,
) -> None:
    """Create side-by-side privacy-blurred comparison image for Form #2."""
    img = cv2.imread(str(raw_frame))
    if img is None:
        raise FileNotFoundError(raw_frame)
    blurred = blur_privacy_frame(img, sess, EXTRA_PRIVACY_BOXES.get((cid, frame_idx)))

    left = draw_frame_tracks(blurred, xml_b, frame_idx, f"B (ann2) - {cid} f{frame_idx:02d} {title_suffix}")
    right = draw_frame_tracks(blurred, xml_c, frame_idx, f"C (ann3) - {cid} f{frame_idx:02d} (C side)")
    gap = np.full((left.shape[0], 16, 3), 255, dtype=np.uint8)
    combined = np.hstack([left, gap, right])
    resized = cv2.resize(combined, (1600, 450), interpolation=cv2.INTER_AREA)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), resized, [int(cv2.IMWRITE_JPEG_QUALITY), 92])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--yolo", type=Path, default=DEFAULT_YOLO)
    ap.add_argument("--out-dir", type=Path, default=Path("reports/evidence"))
    args = ap.parse_args()

    sess = ort.InferenceSession(str(args.yolo), providers=["CPUExecutionProvider"])
    build_pair_image(
        "c02",
        0,
        Path("frames/c02/teamA_c02_001.jpg"),
        Path("cvat_export/v0/teamA_c02_ann2.xml"),
        Path("cvat_export/v0/teamA_c02_ann3.xml"),
        args.out_dir / "form2_b_c02_f00_blur.jpg",
        sess,
        "(full carriageway)",
    )
    build_pair_image(
        "c01",
        0,
        Path("frames/c01/teamA_c01_001.jpg"),
        Path("cvat_export/v0/teamA_c01_ann2.xml"),
        Path("cvat_export/v0/teamA_c01_ann3.xml"),
        args.out_dir / "form2_b_c01_f00_blur.jpg",
        sess,
        "(occluded=1 over car + curb)",
    )
    print(f"[OK] Generated blurred Form #2 evidence in {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
