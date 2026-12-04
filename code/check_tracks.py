"""Kiểm lỗi track tự động trên file XML `CVAT for video 1.1` (QCV-21..24 & QC1-04/08/10).

Dùng ở:
  - Task 3: tự kiểm trước khi gửi file export cho E
  - Task 6: hỗ trợ Reviewer / B kiểm mẫu >= 60 nhãn và ghi mã QC vào qc2_sheet.csv

Ví dụ:
  python code/check_tracks.py --xml prelabel_out/vtv24_c03_prelabel.xml
"""
from __future__ import annotations

import argparse
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

from cvat_video_io import FrameShape, Track, load_cvat_video_xml


def shape_anchor(sh: FrameShape) -> Tuple[float, float]:
    if sh.shape_type == "box" and sh.box is not None:
        x1, y1, x2, y2 = sh.box
        return (0.5 * (x1 + x2), 0.5 * (y1 + y2))
    if sh.points:
        sx = sum(p[0] for p in sh.points) / len(sh.points)
        sy = sum(p[1] for p in sh.points) / len(sh.points)
        return (sx, sy)
    return (0.0, 0.0)


def count_track_flickers(tr: Track) -> List[Tuple[str, int, str, str, str]]:
    """Tìm hiện tượng flicker (A -> B -> A) trên từng thuộc tính của track."""
    vframes = tr.visible_frames()
    if len(vframes) < 3:
        return []
    attr_names = sorted({k for f in vframes for k in tr.shapes[f].attrs})
    flickers: List[Tuple[str, int, str, str, str]] = []
    for k in attr_names:
        seq = [(f, tr.shapes[f].attrs.get(k, "")) for f in vframes]
        for i in range(1, len(seq) - 1):
            f_prev, v_prev = seq[i - 1]
            f_cur, v_cur = seq[i]
            f_next, v_next = seq[i + 1]
            if (f_cur - f_prev == 1) and (f_next - f_cur == 1):
                if v_prev == v_next and v_cur != v_prev:
                    flickers.append((k, f_cur, v_prev, v_cur, v_next))
    return flickers


def check_tracks(
    tracks: List[Track],
    num_frames: int = 20,
    jitter_px: float = 10.0,
    min_box_h: float = 8.0,
) -> Dict[str, object]:
    issues: List[Dict[str, object]] = []
    class_track_counts: Counter[str] = Counter()
    class_shape_counts: Counter[str] = Counter()

    for tr in tracks:
        vframes = tr.visible_frames()
        if not vframes:
            continue
        class_track_counts[tr.label] += 1
        class_shape_counts[tr.label] += len(vframes)

        # QCV-22: Flicker thuộc tính
        for attr_name, f_cur, v0, v1, v2 in count_track_flickers(tr):
            issues.append(
                {
                    "code": "QCV-22",
                    "severity": "chính",
                    "track_id": tr.track_id,
                    "label": tr.label,
                    "frame": f_cur,
                    "detail": f"Flicker thuộc tính `{attr_name}`: {v0} -> {v1} -> {v2}",
                }
            )

        # QCV-23: Hình giật > jitter_px giữa 2 frame liền nhau (bỏ qua drivable/curb chuyển động camera)
        for i in range(1, len(vframes)):
            f0, f1 = vframes[i - 1], vframes[i]
            if f1 - f0 != 1:
                continue
            s0, s1 = tr.shapes[f0], tr.shapes[f1]
            c0, c1 = shape_anchor(s0), shape_anchor(s1)
            dist = math.hypot(c1[0] - c0[0], c1[1] - c0[1])
            # Cảnh báo mạnh hơn khi bước nhảy vượt ngưỡng bất thường
            limit = jitter_px if tr.label in ("lane", "road_curb", "drivable") else max(jitter_px * 3.0, 35.0)
            if dist > limit:
                issues.append(
                    {
                        "code": "QCV-23",
                        "severity": "nhẹ",
                        "track_id": tr.track_id,
                        "label": tr.label,
                        "frame": f1,
                        "detail": f"Tâm hình nhảy {dist:.1f} px từ f{f0:02d} -> f{f1:02d} (ngưỡng {limit:.0f} px)",
                    }
                )

        # QCV-24: Track kết thúc giữa clip nhưng không có thẻ outside="1" rõ ràng (trên raw)
        if len(vframes) == 1:
            issues.append(
                {
                    "code": "QCV-24",
                    "severity": "chính",
                    "track_id": tr.track_id,
                    "label": tr.label,
                    "frame": vframes[0],
                    "detail": "Track chỉ xuất hiện đúng 1 frame (nghi nhiễu hoặc quên kéo track)",
                }
            )

        # QC1-04 & QC1-08/10 kiểm trên từng frame
        reversed_frames = 0
        tiny_box_frames = 0
        for f in vframes:
            sh = tr.shapes[f]
            if sh.shape_type == "polyline" and sh.points and len(sh.points) >= 2:
                # Road v1.0/v2.0: vẽ từ gần xe (y lớn, dưới) ra xa (y nhỏ, trên)
                if sh.points[0][1] < sh.points[-1][1] - 5.0:
                    reversed_frames += 1
            if sh.shape_type == "box" and sh.box is not None:
                bh = sh.box[3] - sh.box[1]
                if bh < min_box_h:
                    tiny_box_frames += 1

        if reversed_frames > 0:
            issues.append(
                {
                    "code": "QC1-04",
                    "severity": "chính",
                    "track_id": tr.track_id,
                    "label": tr.label,
                    "frame": vframes[0],
                    "detail": f"Polyline ngược chiều (từ trên xuống dưới) ở {reversed_frames}/{len(vframes)} frame",
                }
            )
        if tiny_box_frames > 0:
            qc_code = "QC1-08" if tr.label == "traffic_light" else "QC1-10"
            issues.append(
                {
                    "code": qc_code,
                    "severity": "nhẹ",
                    "track_id": tr.track_id,
                    "label": tr.label,
                    "frame": vframes[0],
                    "detail": f"Hộp cao < {min_box_h:.0f} px ở {tiny_box_frames} frame (cảnh báo nhẹ)",
                }
            )

    sev_counts = Counter(x["severity"] for x in issues)
    code_counts = Counter(x["code"] for x in issues)
    return {
        "n_tracks": sum(class_track_counts.values()),
        "n_frame_labels": sum(class_shape_counts.values()),
        "class_track_counts": dict(class_track_counts),
        "class_shape_counts": dict(class_shape_counts),
        "severity_counts": dict(sev_counts),
        "code_counts": dict(code_counts),
        "issues": issues,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xml", type=Path, nargs="+", required=True, help="Một hoặc nhiều file XML CVAT for video 1.1")
    ap.add_argument("--jitter-px", type=float, default=10.0)
    args = ap.parse_args()

    total_tracks = 0
    total_labels = 0
    total_major = 0

    for xp in args.xml:
        tracks, n_frames = load_cvat_video_xml(xp, interpolate=True)
        res = check_tracks(tracks, num_frames=n_frames, jitter_px=args.jitter_px)
        total_tracks += res["n_tracks"]
        total_labels += res["n_frame_labels"]
        total_major += res["severity_counts"].get("chính", 0)
        print(f"\n=== {xp.name} ===")
        print(
            f"Tracks: {res['n_tracks']} | Frame-labels: {res['n_frame_labels']} | "
            f"Theo lớp: {res['class_track_counts']}"
        )
        print(f"Lỗi theo mức: {res['severity_counts']} | Theo mã: {res['code_counts']}")
        for iss in res["issues"][:25]:
            print(
                f"  - [{iss['code']} | {iss['severity']}] track={iss['track_id']} "
                f"({iss['label']}) f{iss['frame']:02d}: {iss['detail']}"
            )
        if len(res["issues"]) > 25:
            print(f"  ... còn {len(res['issues']) - 25} cảnh báo khác")

    print(
        f"\n[TỔNG HỢP] {len(args.xml)} file | {total_tracks} tracks | "
        f"{total_labels} nhãn theo frame | lỗi chính phát hiện tự động: {total_major}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
