"""Đo đồng thuận (IAA) cho video CVAT for video 1.1 & so với team-gold (Task 4 & Task 6).

Hoàn toàn thuần Python + numpy (không cần sklearn/scipy), dễ giải thích công thức khi coach hỏi:
  1. F1 theo lớp: ghép cặp tham lam theo IoU >= 0.5 (box/polygon) hoặc lệch vạch <= 25 px (polyline).
  2. Độ lệch đường vạch (px): khoảng cách trung bình hai chiều giữa 2 polyline (mục tiêu <= 5 px).
  3. Cohen's kappa: tính trực tiếp từ ma trận nhầm lẫn trên các cặp thuộc tính đã khớp.
  4. ID switch: số lần ánh xạ cặp track (id_A <-> id_B) bị đổi giữa các frame của cùng vật.
  5. Flicker: số lần thuộc tính nhảy A -> B -> A giữa 3 frame liên tiếp.

Ví dụ:
  # So 2 người:
  python code/iaa_video.py --pair A B file_ann1.xml file_ann2.xml

  # So đủ 3 cặp A-B, A-C, B-C trên c01 & c02:
  python code/iaa_video.py --clip c01 ann1.xml ann2.xml ann3.xml --clip c02 c02_ann1.xml c02_ann2.xml c02_ann3.xml --out reports/iaa_v0.md --json reports/iaa_v0.json

  # So sánh với team-gold (gold_compare ở Task 6):
  python code/iaa_video.py --gold c01 c01_gold.xml c01_ann1.xml c01_ann2.xml c01_ann3.xml
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from check_tracks import count_track_flickers
from cvat_video_io import FrameShape, Point, Track, load_cvat_video_xml


# --------------------------------------------------------------------------- Hình học
def box_iou(
    a: Tuple[float, float, float, float], b: Tuple[float, float, float, float]
) -> float:
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return inter / union if union > 0.0 else 0.0


def _points_bbox(pts: Sequence[Point]) -> Tuple[float, float, float, float]:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def _point_in_poly_grid(pts: Sequence[Point], xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """Ray-casting thuần numpy cho polygon (dự phòng khi không có cv2)."""
    n = len(pts)
    inside = np.zeros(xs.shape, dtype=bool)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        cond = ((yi > ys) != (yj > ys)) & (
            xs < (xj - xi) * (ys - yi) / ((yj - yi) + 1e-12) + xi
        )
        inside ^= cond
        j = i
    return inside


def polygon_iou(pts_a: Sequence[Point], pts_b: Sequence[Point]) -> float:
    """Tính IoU của hai polygon (dùng cv2.fillPoly nếu có, nếu không dùng raster lưới numpy)."""
    if len(pts_a) < 3 or len(pts_b) < 3:
        return 0.0
    ba, bb = _points_bbox(pts_a), _points_bbox(pts_b)
    if box_iou(ba, bb) == 0.0:
        return 0.0
    x0 = int(math.floor(min(ba[0], bb[0])))
    y0 = int(math.floor(min(ba[1], bb[1])))
    x1 = int(math.ceil(max(ba[2], bb[2])))
    y1 = int(math.ceil(max(ba[3], bb[3])))
    w = max(1, x1 - x0 + 1)
    h = max(1, y1 - y0 + 1)
    scale = min(1.0, 256.0 / max(w, h))
    gw = max(2, int(round(w * scale)))
    gh = max(2, int(round(h * scale)))

    try:
        import cv2

        pa = np.round([[(p[0] - x0) * scale, (p[1] - y0) * scale] for p in pts_a]).astype(np.int32)
        pb = np.round([[(p[0] - x0) * scale, (p[1] - y0) * scale] for p in pts_b]).astype(np.int32)
        ma = np.zeros((gh, gw), dtype=np.uint8)
        mb = np.zeros((gh, gw), dtype=np.uint8)
        cv2.fillPoly(ma, [pa], 1)
        cv2.fillPoly(mb, [pb], 1)
        inter = int(np.logical_and(ma, mb).sum())
        union = int(np.logical_or(ma, mb).sum())
        return inter / union if union > 0 else 0.0
    except Exception:
        gx = np.linspace(x0, x1, gw)
        gy = np.linspace(y0, y1, gh)
        xx, yy = np.meshgrid(gx, gy)
        ma = _point_in_poly_grid(pts_a, xx, yy)
        mb = _point_in_poly_grid(pts_b, xx, yy)
        inter = int(np.logical_and(ma, mb).sum())
        union = int(np.logical_or(ma, mb).sum())
        return inter / union if union > 0 else 0.0


def sample_polyline(pts: Sequence[Point], step_px: float = 8.0) -> np.ndarray:
    """Lấy mẫu đều các điểm dọc theo polyline để đo khoảng cách chính xác."""
    if not pts:
        return np.zeros((0, 2), dtype=np.float64)
    if len(pts) == 1:
        return np.array(pts, dtype=np.float64)
    out = [pts[0]]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(math.ceil(seg / step_px)))
        for k in range(1, n + 1):
            t = k / n
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return np.array(out, dtype=np.float64)


def polyline_mean_distance(pts_a: Sequence[Point], pts_b: Sequence[Point]) -> float:
    """Khoảng cách trung bình hai chiều (px) giữa hai polyline (mục tiêu <= 5 px)."""
    sa = sample_polyline(pts_a)
    sb = sample_polyline(pts_b)
    if len(sa) == 0 or len(sb) == 0:
        return 1e9
    diff = sa[:, None, :] - sb[None, :, :]
    dmat = np.sqrt((diff ** 2).sum(axis=-1))
    d_ab = float(dmat.min(axis=1).mean())
    d_ba = float(dmat.min(axis=0).mean())
    return 0.5 * (d_ab + d_ba)


# --------------------------------------------------------------------------- Thống kê
def cohen_kappa(y1: Sequence[str], y2: Sequence[str]) -> Optional[float]:
    """Tính Cohen's kappa thuần Python: k = (po - pe) / (1 - pe)."""
    n = len(y1)
    if n == 0:
        return None
    labels = sorted(set(y1) | set(y2))
    po = sum(1 for a, b in zip(y1, y2) if a == b) / n
    c1 = Counter(y1)
    c2 = Counter(y2)
    pe = sum((c1[lb] / n) * (c2[lb] / n) for lb in labels)
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    return (po - pe) / (1.0 - pe)


def prf1(tp: int, fp: int, fn: int) -> Tuple[float, float, float]:
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return prec, rec, f1


# --------------------------------------------------------------------------- So sánh 2 file XML
def compare_pair(
    tracks_a: List[Track],
    tracks_b: List[Track],
    iou_thr: float = 0.5,
    poly_match_px: float = 25.0,
) -> Dict[str, object]:
    # Gom shape hiển thị theo (frame, label)
    by_fl_a: Dict[Tuple[int, str], List[Tuple[int, FrameShape]]] = defaultdict(list)
    by_fl_b: Dict[Tuple[int, str], List[Tuple[int, FrameShape]]] = defaultdict(list)

    all_labels = set()
    all_frames = set()
    for tr in tracks_a:
        all_labels.add(tr.label)
        for f in tr.visible_frames():
            all_frames.add(f)
            by_fl_a[(f, tr.label)].append((tr.track_id, tr.shapes[f]))
    for tr in tracks_b:
        all_labels.add(tr.label)
        for f in tr.visible_frames():
            all_frames.add(f)
            by_fl_b[(f, tr.label)].append((tr.track_id, tr.shapes[f]))

    class_counts: Dict[str, Dict[str, int]] = {
        lb: {"tp": 0, "fp": 0, "fn": 0} for lb in sorted(all_labels)
    }
    polyline_dists: List[float] = []
    attr_pairs: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
    frame_disagreements: Counter[Tuple[int, str]] = Counter()

    # Theo dõi ánh xạ ID giữa A và B theo frame để đếm ID switch
    last_b_for_a: Dict[Tuple[str, int], int] = {}
    last_a_for_b: Dict[Tuple[str, int], int] = {}
    id_switches = 0

    for f in sorted(all_frames):
        for lb in sorted(all_labels):
            items_a = by_fl_a.get((f, lb), [])
            items_b = by_fl_b.get((f, lb), [])
            if not items_a and not items_b:
                continue

            # Tính ma trận điểm tương đồng và ghép tham lam từ cao xuống thấp
            cands: List[Tuple[float, float, int, int]] = []  # (score, raw_dist, ia, ib)
            for ia, (_, sa) in enumerate(items_a):
                for ib, (_, sb) in enumerate(items_b):
                    if sa.shape_type != sb.shape_type:
                        continue
                    if sa.shape_type == "box" and sa.box and sb.box:
                        sc = box_iou(sa.box, sb.box)
                        if sc >= iou_thr:
                            cands.append((sc, 0.0, ia, ib))
                    elif sa.shape_type == "polygon" and sa.points and sb.points:
                        sc = polygon_iou(sa.points, sb.points)
                        if sc >= iou_thr:
                            cands.append((sc, 0.0, ia, ib))
                    elif sa.shape_type == "polyline" and sa.points and sb.points:
                        d = polyline_mean_distance(sa.points, sb.points)
                        if d <= poly_match_px:
                            cands.append((1.0 / (1.0 + d), d, ia, ib))

            cands.sort(key=lambda x: x[0], reverse=True)
            used_a, used_b = set(), set()
            matched_pairs: List[Tuple[int, int, float]] = []
            for sc, raw_d, ia, ib in cands:
                if ia in used_a or ib in used_b:
                    continue
                used_a.add(ia)
                used_b.add(ib)
                matched_pairs.append((ia, ib, raw_d))

            tp = len(matched_pairs)
            fp = len(items_a) - tp
            fn = len(items_b) - tp
            class_counts[lb]["tp"] += tp
            class_counts[lb]["fp"] += fp
            class_counts[lb]["fn"] += fn
            if fp + fn > 0:
                frame_disagreements[(f, lb)] += fp + fn

            for ia, ib, raw_d in matched_pairs:
                tid_a, sa = items_a[ia]
                tid_b, sb = items_b[ib]
                if sa.shape_type == "polyline":
                    polyline_dists.append(raw_d)
                # Thuộc tính cho Cohen's kappa
                common_attrs = sorted(set(sa.attrs) & set(sb.attrs))
                for k in common_attrs:
                    attr_pairs[f"{lb}.{k}"].append((sa.attrs[k], sb.attrs[k]))
                    if sa.attrs[k] != sb.attrs[k]:
                        frame_disagreements[(f, f"{lb}.{k}")] += 1
                # Đếm ID switch chéo giữa 2 người
                key_a = (lb, tid_a)
                key_b = (lb, tid_b)
                switched = False
                if key_a in last_b_for_a and last_b_for_a[key_a] != tid_b:
                    switched = True
                if key_b in last_a_for_b and last_a_for_b[key_b] != tid_a:
                    switched = True
                if switched:
                    id_switches += 1
                last_b_for_a[key_a] = tid_b
                last_a_for_b[key_b] = tid_a

    # Tổng hợp F1 theo lớp và tổng thể
    per_class = {}
    tot_tp = tot_fp = tot_fn = 0
    for lb, cnt in class_counts.items():
        p, r, f1 = prf1(cnt["tp"], cnt["fp"], cnt["fn"])
        per_class[lb] = {**cnt, "precision": p, "recall": r, "f1": f1}
        tot_tp += cnt["tp"]
        tot_fp += cnt["fp"]
        tot_fn += cnt["fn"]
    ov_p, ov_r, ov_f1 = prf1(tot_tp, tot_fp, tot_fn)

    # Cohen's kappa theo thuộc tính & gộp
    per_attr_kappa: Dict[str, Optional[float]] = {}
    all_y1, all_y2 = [], []
    for ak, pairs in sorted(attr_pairs.items()):
        y1 = [p[0] for p in pairs]
        y2 = [p[1] for p in pairs]
        per_attr_kappa[ak] = cohen_kappa(y1, y2)
        all_y1.extend([f"{ak}={v}" for v in y1])
        all_y2.extend([f"{ak}={v}" for v in y2])
    overall_kappa = cohen_kappa(all_y1, all_y2)

    flicker_a = sum(len(count_track_flickers(tr)) for tr in tracks_a)
    flicker_b = sum(len(count_track_flickers(tr)) for tr in tracks_b)

    return {
        "overall": {
            "tp": tot_tp,
            "fp": tot_fp,
            "fn": tot_fn,
            "precision": ov_p,
            "recall": ov_r,
            "f1": ov_f1,
            "high_f1_warning": ov_f1 > 0.95,
        },
        "per_class": per_class,
        "polyline_mean_px": float(np.mean(polyline_dists)) if polyline_dists else None,
        "polyline_n_matched": len(polyline_dists),
        "overall_kappa": overall_kappa,
        "per_attr_kappa": per_attr_kappa,
        "id_switches": id_switches,
        "flicker_a": flicker_a,
        "flicker_b": flicker_b,
        "top_disagreements": [
            {"frame": f, "target": t, "count": c}
            for (f, t), c in frame_disagreements.most_common(5)
        ],
    }


def format_report_md(title: str, rows: List[Tuple[str, str, Dict[str, object]]]) -> str:
    lines = [
        f"# {title}",
        "",
        "| Clip | Cặp so sánh | F1 tổng | Lệch vạch (px) | Cohen's kappa | ID switch | Flicker (A / B) | Cảnh báo |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    all_class_f1: Dict[str, List[float]] = defaultdict(list)
    all_attr_k: Dict[str, List[float]] = defaultdict(list)

    for clip_id, pair_name, res in rows:
        ov = res["overall"]
        px = f"{res['polyline_mean_px']:.2f}" if res["polyline_mean_px"] is not None else "—"
        kp = f"{res['overall_kappa']:.3f}" if res["overall_kappa"] is not None else "—"
        warn = "F1>0.95 (kiểm tra!)" if ov["high_f1_warning"] else "OK"
        lines.append(
            f"| `{clip_id}` | `{pair_name}` | {ov['f1']:.3f} | {px} | {kp} | "
            f"{res['id_switches']} | {res['flicker_a']} / {res['flicker_b']} | {warn} |"
        )
        for lb, st in res["per_class"].items():
            all_class_f1[lb].append(st["f1"])
        for ak, kv in res["per_attr_kappa"].items():
            if kv is not None:
                all_attr_k[ak].append(kv)

    lines += ["", "## F1 trung bình theo lớp (từ thấp lên cao)", "", "| Lớp | F1 TB | Ghi chú |", "| --- | ---: | --- |"]
    ranked_cls = sorted(((lb, float(np.mean(vs))) for lb, vs in all_class_f1.items()), key=lambda x: x[1])
    for lb, val in ranked_cls:
        note = "Cần sửa guideline (Task 5)" if val < 0.75 else ("Đạt tốt" if val >= 0.85 else "Trung bình")
        lines.append(f"| `{lb}` | {val:.3f} | {note} |")

    if all_attr_k:
        lines += ["", "## Cohen's kappa theo thuộc tính", "", "| Thuộc tính | Kappa TB | Đánh giá |", "| --- | ---: | --- |"]
        ranked_k = sorted(((ak, float(np.mean(vs))) for ak, vs in all_attr_k.items()), key=lambda x: x[1])
        for ak, val in ranked_k:
            note = "Cần sửa quy tắc (<0.6)" if val < 0.6 else ("Tốt (>=0.8)" if val >= 0.8 else "Chấp nhận được")
            lines.append(f"| `{ak}` | {val:.3f} | {note} |")

    # Top 3 chỗ đồng thuận thấp nhất
    weakest = [(f"Lớp `{lb}` (F1={val:.3f})", val) for lb, val in ranked_cls] + [
        (f"Thuộc tính `{ak}` (kappa={val:.3f})", val) for ak, val in sorted(
            ((ak, float(np.mean(vs))) for ak, vs in all_attr_k.items()), key=lambda x: x[1]
        )
    ]
    weakest.sort(key=lambda x: x[1])
    lines += ["", "## Top 3 chỗ đồng thuận thấp nhất (đưa vào Task 5)"]
    for i, (desc, _) in enumerate(weakest[:3], start=1):
        lines.append(f"{i}. {desc}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pair", nargs=4, action="append", metavar=("NAME_A", "NAME_B", "XML_A", "XML_B"))
    ap.add_argument(
        "--clip",
        nargs=4,
        action="append",
        metavar=("CLIP_ID", "ANN1_XML", "ANN2_XML", "ANN3_XML"),
        help="So đủ 3 cặp A-B, A-C, B-C cho 1 overlap clip",
    )
    ap.add_argument(
        "--gold",
        nargs="+",
        action="append",
        metavar="ITEM",
        help="Dạng: CLIP_ID GOLD_XML ANN1_XML [ANN2_XML ANN3_XML ...]",
    )
    ap.add_argument("--title", default="Báo cáo đồng thuận video (IAA)")
    ap.add_argument("--iou", type=float, default=0.5)
    ap.add_argument("--poly-px", type=float, default=25.0)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()

    rows: List[Tuple[str, str, Dict[str, object]]] = []
    if args.pair:
        for na, nb, xa, xb in args.pair:
            ta, _ = load_cvat_video_xml(Path(xa))
            tb, _ = load_cvat_video_xml(Path(xb))
            rows.append(("pair", f"{na}-{nb}", compare_pair(ta, tb, args.iou, args.poly_px)))

    if args.clip:
        for cid, x1, x2, x3 in args.clip:
            t1, _ = load_cvat_video_xml(Path(x1))
            t2, _ = load_cvat_video_xml(Path(x2))
            t3, _ = load_cvat_video_xml(Path(x3))
            rows.append((cid, "A-B", compare_pair(t1, t2, args.iou, args.poly_px)))
            rows.append((cid, "A-C", compare_pair(t1, t3, args.iou, args.poly_px)))
            rows.append((cid, "B-C", compare_pair(t2, t3, args.iou, args.poly_px)))

    if args.gold:
        for grp in args.gold:
            cid, gpath, *apaths = grp
            tg, _ = load_cvat_video_xml(Path(gpath))
            for idx, xp in enumerate(apaths, start=1):
                ta, _ = load_cvat_video_xml(Path(xp))
                rows.append((cid, f"ann{idx}-vs-gold", compare_pair(ta, tg, args.iou, args.poly_px)))

    if not rows:
        ap.error("Cần truyền ít nhất một trong --pair, --clip hoặc --gold.")

    md = format_report_md(args.title, rows)
    print(md)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        payload = [{"clip": c, "pair": p, "result": r} for c, p, r in rows]
        args.json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
