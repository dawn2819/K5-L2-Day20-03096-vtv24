"""Kiểm tra quy cách dữ liệu tự động (QCD-25 & QCD-27) cho Lab Day 20.

Kiểm tra:
  - QCD-25 (nặng): sources.csv đủ dòng cho từng clip, đủ cột nguồn & giấy phép hợp lệ, không dùng nguồn cấm.
  - QCD-27 (nhẹ): đúng 20 frame/clip, rộng 1280 px, tên đúng thứ tự %03d, không có frame trùng (MD5).
  - Loại cảnh: đủ 4 loại bắt buộc (>= 2 mỗi loại) và >= 2 overlap clip.

Chạy:
  python code/check_dataset.py --frames ../frames --sources ../sources.csv --report reports/dataset_check.md
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple


REQUIRED_COLUMNS = [
    "clip_id",
    "video_file",
    "source_type",
    "url_or_owner",
    "licence_or_consent",
    "recorded_date",
    "location",
    "start_time",
    "scene",
    "conditions",
    "overlap",
    "note",
]

VALID_SOURCE_TYPES = {"tu_quay", "dashcam_nguoi_than", "creative_commons"}
BANNED_KEYWORDS = ["standard youtube", "tiktok", "facebook", "woodscape", "bdd100k"]

SCENE_BUCKETS = {
    "giao_lo_den": ("giao lộ", "đèn"),
    "vach_ro": ("vạch rõ",),
    "hem_vach_mo": ("hẻm", "vạch mờ", "không vạch"),
    "nhieu_bien": ("nhiều biển",),
}


def read_jpeg_size(path: Path) -> Optional[Tuple[int, int]]:
    """Đọc (width, height) trực tiếp từ header JPEG (không phụ thuộc Pillow)."""
    data = path.read_bytes()
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        return None
    i = 2
    n = len(data)
    while i < n:
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9):
            continue
        if marker in (0xC0, 0xC1, 0xC2, 0xC3):
            if i + 7 <= n:
                h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                return w, h
            return None
        if i + 2 > n:
            break
        seg_len = struct.unpack(">H", data[i : i + 2])[0]
        i += seg_len
    return None


def file_md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def classify_scene(scene_text: str) -> List[str]:
    s = scene_text.strip().lower()
    matched = []
    for bucket, kws in SCENE_BUCKETS.items():
        if any(k in s for k in kws):
            matched.append(bucket)
    return matched


def extract_base_url(url_or_owner: str) -> str:
    m = re.search(r"(?:v=|youtu\.be/)([A-Za-z0-9_-]{6,})", url_or_owner)
    if m:
        return f"youtube:{m.group(1)}"
    return url_or_owner.strip().lower()


def audit_dataset(
    frames_dir: Path,
    sources_csv: Path,
    expected_frames: int = 20,
    expected_width: int = 1280,
) -> Dict[str, object]:
    qcd25_errors: List[str] = []
    qcd27_errors: List[str] = []
    advisories: List[str] = []

    # 1. Đọc sources.csv
    if not sources_csv.exists():
        raise FileNotFoundError(f"Không tìm thấy {sources_csv}")
    with sources_csv.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in fieldnames]
        if missing_cols:
            qcd25_errors.append(f"sources.csv thiếu cột bắt buộc: {', '.join(missing_cols)}")
        rows = list(reader)

    rows_by_clip: Dict[str, Dict[str, str]] = {}
    scene_counts: Counter[str] = Counter()
    overlap_clips: List[str] = []
    base_sources: Counter[str] = Counter()
    source_type_counts: Counter[str] = Counter()
    night_rain_count = 0

    for idx, row in enumerate(rows, start=2):
        cid = (row.get("clip_id") or "").strip()
        if not cid:
            qcd25_errors.append(f"Dòng {idx}: thiếu clip_id")
            continue
        if cid in rows_by_clip:
            qcd25_errors.append(f"Clip {cid} bị lặp dòng trong sources.csv")
        rows_by_clip[cid] = row

        stype = (row.get("source_type") or "").strip()
        url_owner = (row.get("url_or_owner") or "").strip()
        lic = (row.get("licence_or_consent") or "").strip()
        scene = (row.get("scene") or "").strip()
        cond = (row.get("conditions") or "").strip().lower()
        ov = (row.get("overlap") or "").strip().lower()

        if stype not in VALID_SOURCE_TYPES:
            qcd25_errors.append(f"{cid}: source_type='{stype}' không hợp lệ ({sorted(VALID_SOURCE_TYPES)})")
        else:
            source_type_counts[stype] += 1

        if not url_owner:
            qcd25_errors.append(f"{cid}: thiếu url_or_owner (QCD-25 -> Hold)")
        if not lic:
            qcd25_errors.append(f"{cid}: thiếu licence_or_consent (QCD-25 -> Hold)")

        joined_meta = f"{url_owner} {lic}".lower()
        for banned in BANNED_KEYWORDS:
            if banned in joined_meta:
                qcd25_errors.append(f"{cid}: phát hiện từ khóa nguồn cấm '{banned}' (QCD-25 -> loại clip)")

        for b in classify_scene(scene):
            scene_counts[b] += 1
        if ov in ("yes", "true", "1", "x"):
            overlap_clips.append(cid)
        if any(k in cond for k in ("đêm", "dem", "night", "mưa", "mua", "rain")):
            night_rain_count += 1
        if url_owner:
            base_sources[extract_base_url(url_owner)] += 1

    # Kiểm tra phân bố loại cảnh & overlap
    for b, label in [
        ("giao_lo_den", "giao lộ có đèn"),
        ("vach_ro", "vạch rõ"),
        ("hem_vach_mo", "hẻm / vạch mờ"),
        ("nhieu_bien", "nhiều biển"),
    ]:
        if scene_counts[b] < 2:
            advisories.append(f"Loại cảnh '{label}' chỉ có {scene_counts[b]} clip (yêu cầu >= 2).")
    if len(overlap_clips) < 2:
        qcd27_errors.append(f"Số overlap clip là {len(overlap_clips)} (yêu cầu >= 2).")
    if night_rain_count == 0:
        advisories.append("Chưa có clip ban đêm hoặc trời mưa (khuyến nghị >= 1, không bắt buộc).")
    if len(base_sources) < len(rows_by_clip):
        advisories.append(
            f"Chỉ có {len(base_sources)} nguồn video gốc cho {len(rows_by_clip)} clip "
            f"(rubric khuyến nghị 10 video khác nhau; ghi rõ vào 'Rủi ro còn lại' của decision.md)."
        )

    # 2. Kiểm tra thư mục frames/
    if not frames_dir.exists():
        raise FileNotFoundError(f"Không tìm thấy thư mục frames: {frames_dir}")
    clip_dirs = sorted(p for p in frames_dir.iterdir() if p.is_dir())
    clip_stats: List[Dict[str, object]] = []
    global_hashes: Dict[str, List[str]] = defaultdict(list)

    dir_names = {d.name for d in clip_dirs}
    for cid in sorted(dir_names - set(rows_by_clip)):
        qcd25_errors.append(f"Thư mục frames/{cid} chưa có dòng tương ứng trong sources.csv (QCD-25).")
    for cid in sorted(set(rows_by_clip) - dir_names):
        qcd27_errors.append(f"Clip {cid} có trong sources.csv nhưng thiếu thư mục frames/{cid} (QCD-27).")

    total_frames = 0
    for cdir in clip_dirs:
        cid = cdir.name
        jpgs = sorted(cdir.glob("*.jpg")) + sorted(cdir.glob("*.jpeg"))
        total_frames += len(jpgs)
        widths = Counter()
        heights = Counter()
        local_hashes = set()
        dup_local = 0
        seq_ok = True
        expected_nums = list(range(1, len(jpgs) + 1))
        found_nums = []

        for jp in jpgs:
            m = re.search(r"_(\d{3})\.jpe?g$", jp.name, re.IGNORECASE)
            if m:
                found_nums.append(int(m.group(1)))
            else:
                seq_ok = False
                qcd27_errors.append(f"{cid}/{jp.name}: sai mẫu đặt tên kết thúc bằng _%03d.jpg")

            sz = read_jpeg_size(jp)
            if sz is None:
                qcd27_errors.append(f"{cid}/{jp.name}: không đọc được kích thước JPEG")
            else:
                w, h = sz
                widths[w] += 1
                heights[h] += 1
                if w != expected_width:
                    qcd27_errors.append(f"{cid}/{jp.name}: rộng {w}px != {expected_width}px")

            hsh = file_md5(jp)
            if hsh in local_hashes:
                dup_local += 1
            local_hashes.add(hsh)
            global_hashes[hsh].append(f"{cid}/{jp.name}")

        if len(jpgs) != expected_frames:
            qcd27_errors.append(f"{cid}: có {len(jpgs)} frame (yêu cầu đúng {expected_frames})")
        if seq_ok and found_nums != expected_nums:
            qcd27_errors.append(f"{cid}: thứ tự số frame không liên tục 001..{expected_frames:03d}")
            seq_ok = False
        if dup_local > 0:
            qcd27_errors.append(f"{cid}: phát hiện {dup_local} frame trùng lặp trong clip")

        clip_stats.append(
            {
                "clip_id": cid,
                "frames": len(jpgs),
                "unique_frames": len(local_hashes),
                "resolution": f"{next(iter(widths), 0)}x{next(iter(heights), 0)}",
                "seq_ok": seq_ok,
                "overlap": cid in overlap_clips,
                "scene": rows_by_clip.get(cid, {}).get("scene", "(thiếu)"),
                "first_file": jpgs[0].name if jpgs else "",
            }
        )

    cross_dups = [paths for paths in global_hashes.values() if len(paths) > 1]
    if cross_dups:
        qcd27_errors.append(f"Có {len(cross_dups)} nhóm ảnh trùng MD5 (ví dụ: {cross_dups[0][:2]}).")

    return {
        "n_clips": len(clip_dirs),
        "total_frames": total_frames,
        "overlap_clips": overlap_clips,
        "scene_counts": dict(scene_counts),
        "source_type_counts": dict(source_type_counts),
        "unique_base_sources": len(base_sources),
        "night_rain_count": night_rain_count,
        "clip_stats": clip_stats,
        "qcd25_errors": qcd25_errors,
        "qcd27_errors": qcd27_errors,
        "advisories": advisories,
    }


def format_markdown(res: Dict[str, object]) -> str:
    lines = [
        "# Báo cáo kiểm tra dữ liệu (QCD-25 & QCD-27)",
        "",
        f"- **Tổng số clip / frame:** `{res['n_clips']}` clip / `{res['total_frames']}` frame",
        f"- **Overlap clips:** `{', '.join(res['overlap_clips'])}`",
        f"- **Phân loại nguồn:** `{res['source_type_counts']}` (`{res['unique_base_sources']}` video gốc)",
        f"- **Phân loại cảnh:** `{res['scene_counts']}` (ban đêm/mưa: `{res['night_rain_count']}`)",
        f"- **Lỗi nặng `QCD-25`:** `{len(res['qcd25_errors'])}`",
        f"- **Lỗi nhẹ `QCD-27`:** `{len(res['qcd27_errors'])}`",
        "",
        "| Clip | Frames | Unique | Kích thước | Thứ tự `%03d` | Overlap | Loại cảnh | Ảnh đầu |",
        "| --- | ---: | ---: | --- | --- | --- | --- | --- |",
    ]
    for s in res["clip_stats"]:
        lines.append(
            f"| `{s['clip_id']}` | {s['frames']} | {s['unique_frames']} | {s['resolution']} | "
            f"{'OK' if s['seq_ok'] else 'LỖI'} | {'yes' if s['overlap'] else ''} | "
            f"{s['scene']} | `{s['first_file']}` |"
        )
    if res["qcd25_errors"]:
        lines += ["", "## Lỗi QCD-25 (nặng)"] + [f"- {e}" for e in res["qcd25_errors"]]
    if res["qcd27_errors"]:
        lines += ["", "## Lỗi QCD-27 (nhẹ)"] + [f"- {e}" for e in res["qcd27_errors"]]
    if res["advisories"]:
        lines += ["", "## Lưu ý / Rủi ro cần ghi vào `decision.md` & Slide"] + [
            f"- {a}" for a in res["advisories"]
        ]
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frames", type=Path, default=Path("../frames"))
    ap.add_argument("--sources", type=Path, default=Path("../sources.csv"))
    ap.add_argument("--expected-frames", type=int, default=20)
    ap.add_argument("--expected-width", type=int, default=1280)
    ap.add_argument("--report", type=Path, default=None, help="Đường dẫn file .md để lưu báo cáo")
    args = ap.parse_args()

    res = audit_dataset(args.frames, args.sources, args.expected_frames, args.expected_width)
    md = format_markdown(res)
    print(md)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(md, encoding="utf-8")
        print(f"[OK] Đã lưu báo cáo -> {args.report}")
    return 1 if (res["qcd25_errors"] or res["qcd27_errors"]) else 0


if __name__ == "__main__":
    sys.exit(main())
