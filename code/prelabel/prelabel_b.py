"""Run offline YOLOP + YOLOv8n ONNX pre-label tool on Person B's clips."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import onnxruntime as ort

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from prelabel_c import process_clip  # noqa: E402

DEFAULT_MODELS_DIR = Path(
    r"C:\Users\vud20\.gemini\antigravity\brain\0e62b995-876b-4783-985c-e6031e526083\scratch\models"
)
B_CLIPS = (
    ("c01", "teamA_c01_ann2"),
    ("c02", "teamA_c02_ann2"),
    ("c03", "teamA_c03"),
    ("c05", "teamA_c05"),
    ("c06", "teamA_c06"),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models-dir", type=Path, default=DEFAULT_MODELS_DIR)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "cvat_export" / "prelabel" / "tool_b",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parents[2]
    yolop_path = args.models_dir / "yolop-640-640.onnx"
    yolo_path = args.models_dir / "yolov8n.onnx"
    if not yolop_path.is_file() or not yolo_path.is_file():
        raise FileNotFoundError(f"Missing ONNX models in {args.models_dir}")

    yolop = ort.InferenceSession(str(yolop_path), providers=["CPUExecutionProvider"])
    yolo = ort.InferenceSession(str(yolo_path), providers=["CPUExecutionProvider"])

    for cid, tname in B_CLIPS:
        stats = process_clip(
            root / "frames" / cid,
            tname,
            yolop,
            yolo,
            args.out_dir / f"{tname}_tool.xml",
            args.out_dir / f"preview_{cid}.jpg",
        )
        print(f"{tname}: {stats}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
