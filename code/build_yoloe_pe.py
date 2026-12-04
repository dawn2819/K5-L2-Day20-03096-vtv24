"""Tính trước text-prompt embeddings (PE) cho YOLOE hoàn toàn offline từ model cục bộ.

Dùng `day08/.venv` (có sẵn `clip` + `ultralytics`) và file cục bộ:
  - D:\\VinAI\\day08\\models\\yoloe-26s-seg.pt
  - D:\\VinAI\\day08\\models\\mobileclip2_b.ts

Tuyệt đối chặn mọi tải xuống mạng bằng cách trỏ `attempt_download_asset` chỉ về thư mục model cục bộ.
Kết quả lưu ra `models/yoloe_road_pe.pt` (~50 KB) để `prelabel_video.py` chạy tăng tốc GPU trên `day18/.venv`.
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

DEFAULT_MODELS_DIR = Path(r"D:\VinAI\day08\models")
DEFAULT_PROMPTS = [
    "asphalt road",
    "road surface",
    "traffic sign",
    "road sign",
    "street sign",
    "traffic light",
    "lane marking",
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models-dir", type=Path, default=DEFAULT_MODELS_DIR)
    ap.add_argument("--yoloe-weights", type=Path, default=DEFAULT_MODELS_DIR / "yoloe-26s-seg.pt")
    ap.add_argument("--out", type=Path, default=Path("models/yoloe_road_pe.pt"))
    ap.add_argument("--prompts", nargs="+", default=DEFAULT_PROMPTS)
    args = ap.parse_args()

    os.environ.setdefault("YOLO_CONFIG_DIR", str(Path(tempfile.gettempdir()) / "yolo_cfg_day20"))
    os.environ["HF_HUB_OFFLINE"] = "1"

    if not args.yoloe_weights.exists():
        raise FileNotFoundError(f"Thiếu model cục bộ: {args.yoloe_weights}")

    # Chặn hoàn toàn tải mạng: chỉ chấp nhận file đã có sẵn trong models_dir
    import ultralytics.utils.downloads as udl

    local_dir = args.models_dir

    def offline_asset(file, *a, **kw):
        p = Path(str(file))
        if p.exists():
            return str(p)
        cand = local_dir / p.name
        if cand.exists():
            return str(cand)
        # Fallback: mobileclip_blt.ts -> mobileclip2_b.ts nếu có sẵn
        if "mobileclip" in p.name.lower():
            for alt in sorted(local_dir.glob("mobileclip*.ts")):
                return str(alt)
        raise FileNotFoundError(
            f"[OFFLINE GUARD] Không tìm thấy file cục bộ cho '{file}' trong {local_dir}. Đã chặn tải mạng."
        )

    udl.attempt_download_asset = offline_asset

    import torch
    from ultralytics import YOLOE

    model = YOLOE(str(args.yoloe_weights))
    pe = model.get_text_pe(list(args.prompts))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"prompts": list(args.prompts), "pe": pe.detach().cpu()}, str(args.out))
    print(f"[OK] Đã lưu offline text PE shape={tuple(pe.shape)} cho {len(args.prompts)} prompt -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
