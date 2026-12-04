"""Đánh giá hiệu quả Pre-label ở Task 2: đếm giữ / sửa / xoá / bỏ sót & ID switch.

So sánh file pre-label gốc (`prelabel.xml`) với file đã sửa tay (`edited.xml`) trên cùng clip (mặc định `c03`):
  - giữ (accept): track khớp, IoU TB >= 0.90 (hoặc lệch vạch <= 3 px), cùng tập frame (>=90%) và không đổi thuộc tính
  - sửa (edit): track khớp nhưng người đã chỉnh tọa độ, phạm vi frame hoặc thuộc tính
  - xoá (delete): track có trong pre-label nhưng bị người xoá (không có track tương ứng trong edited)
  - bỏ sót (missed): track có trong edited nhưng pre-label không phát hiện ra
  - ID switch trước khi sửa: số trường hợp 1 vật thật trong `edited.xml` bị tách thành >= 2 track ID trong `prelabel.xml`

Ví dụ:
  python code/prelabel_eval.py --pre prelabel_out/vtv24_c03_prelabel.xml --edited cvat_export/vtv24_c03_ann1.xml --out reports/prelabel_eval_c03.md
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

from cvat_video_io import Track, load_cvat_video_xml
from iaa_video import box_iou, polygon_iou, polyline_mean_distance


def track_similarity(
    pre_tr: Track,
    ed_tr: Track,
    poly_match_px: float = 25.0,
) -> Tuple[float, float, bool, float]:
    """Trả về (mean_sim_score, frame_overlap_ratio, attrs_identical, mean_poly_px)."""
    if pre_tr.label != ed_tr.label:
        return (0.0, 0.0, False, 1e9)
    fp = set(pre_tr.visible_frames())
    fe = set(ed_tr.visible_frames())
    common = sorted(fp & fe)
    union = fp | fe
    if not common or not union:
        return (0.0, 0.0, False, 1e9)
    overlap_ratio = len(common) / len(union)

    scores: List[float] = []
    poly_dists: List[float] = []
    attrs_same = True

    for f in common:
        sa = pre_tr.shapes[f]
        sb = ed_tr.shapes[f]
        if sa.shape_type != sb.shape_type:
            return (0.0, 0.0, False, 1e9)
        if sa.shape_type == "box" and sa.box and sb.box:
            scores.append(box_iou(sa.box, sb.box))
        elif sa.shape_type == "polygon" and sa.points and sb.points:
            scores.append(polygon_iou(sa.points, sb.points))
        elif sa.shape_type == "polyline" and sa.points and sb.points:
            d = polyline_mean_distance(sa.points, sb.points)
            poly_dists.append(d)
            scores.append(max(0.0, 1.0 - d / max(poly_match_px, 1.0)))
        for k in set(sa.attrs) & set(sb.attrs):
            if sa.attrs[k] != sb.attrs[k]:
                attrs_same = False

    mean_sc = sum(scores) / len(scores) if scores else 0.0
    mean_px = sum(poly_dists) / len(poly_dists) if poly_dists else 0.0
    return (mean_sc, overlap_ratio, attrs_same, mean_px)


def evaluate_prelabel(
    pre_tracks: List[Track],
    ed_tracks: List[Track],
    match_iou: float = 0.5,
    accept_iou: float = 0.90,
    accept_poly_px: float = 3.0,
) -> Dict[str, object]:
    pre_vis = [t for t in pre_tracks if t.visible_frames()]
    ed_vis = [t for t in ed_tracks if t.visible_frames()]

    # Tìm mọi cặp ứng viên (pre -> ed)
    cands: List[Tuple[float, int, int, float, bool, float]] = []
    # Đồng thời đếm xem mỗi ed_track bị bao nhiêu pre_track tách nhỏ (ID switch)
    ed_fragments: Dict[int, List[int]] = defaultdict(list)

    for ip, tp in enumerate(pre_vis):
        best_ed_for_frag = None
        best_sc_frag = 0.0
        for ie, te in enumerate(ed_vis):
            sc, ov, same_a, mpx = track_similarity(tp, te)
            if sc >= match_iou:
                cands.append((sc * (0.5 + 0.5 * ov), ip, ie, ov, same_a, mpx))
                if sc > best_sc_frag:
                    best_sc_frag = sc
                    best_ed_for_frag = ie
        if best_ed_for_frag is not None:
            ed_fragments[best_ed_for_frag].append(ip)

    cands.sort(key=lambda x: x[0], reverse=True)
    used_p, used_e = set(), set()
    details: List[Dict[str, object]] = []
    counts = Counter()

    for _, ip, ie, ov, same_a, mpx in cands:
        if ip in used_p or ie in used_e:
            continue
        used_p.add(ip)
        used_e.add(ie)
        tp, te = pre_vis[ip], ed_vis[ie]
        # Kiểm tra điều kiện "giữ nguyên (accept)" vs "sửa (edit)"
        sc, _, _, _ = track_similarity(tp, te)
        st = next(iter(tp.shapes.values())).shape_type
        geom_exact = (mpx <= accept_poly_px) if st == "polyline" else (sc >= accept_iou)
        status = "accept" if (geom_exact and ov >= 0.90 and same_a) else "edit"
        counts[status] += 1
        details.append(
            {
                "pre_id": tp.track_id,
                "ed_id": te.track_id,
                "label": tp.label,
                "status": status,
                "score": round(sc, 3),
                "frame_overlap": round(ov, 2),
                "attrs_same": same_a,
            }
        )

    for ip, tp in enumerate(pre_vis):
        if ip not in used_p:
            counts["delete"] += 1
            details.append(
                {"pre_id": tp.track_id, "ed_id": None, "label": tp.label, "status": "delete", "score": 0.0}
            )
    for ie, te in enumerate(ed_vis):
        if ie not in used_e:
            counts["missed"] += 1
            details.append(
                {"pre_id": None, "ed_id": te.track_id, "label": te.label, "status": "missed", "score": 0.0}
            )

    raw_id_switches = sum(max(0, len(frags) - 1) for frags in ed_fragments.values())
    n_pre = len(pre_vis)
    return {
        "n_pre_tracks": n_pre,
        "n_edited_tracks": len(ed_vis),
        "accept": counts["accept"],
        "edit": counts["edit"],
        "delete": counts["delete"],
        "missed": counts["missed"],
        "accept_rate": counts["accept"] / n_pre if n_pre else 0.0,
        "usable_rate": (counts["accept"] + counts["edit"]) / n_pre if n_pre else 0.0,
        "raw_id_switches": raw_id_switches,
        "details": details,
    }


def format_md(res: Dict[str, object], pre_name: str, ed_name: str) -> str:
    n_pre = res["n_pre_tracks"]
    n_ed = res["n_edited_tracks"]
    lines = [
        "# Đánh giá Pre-label (Task 2)",
        "",
        f"- **Pre-label:** `{pre_name}` (`{n_pre}` tracks)",
        f"- **Bản đã sửa:** `{ed_name}` (`{n_ed}` tracks)",
        f"- **Số ID switch trước khi sửa:** `{res['raw_id_switches']}`",
        "",
        "| Hạng mục | Số track | Tỉ lệ trên tổng pre-label |",
        "| --- | ---: | ---: |",
        f"| Giữ (`accept`) | {res['accept']} | {100.0 * res['accept'] / max(1, n_pre):.1f}% |",
        f"| Sửa (`edit`) | {res['edit']} | {100.0 * res['edit'] / max(1, n_pre):.1f}% |",
        f"| Xoá (`delete`) | {res['delete']} | {100.0 * res['delete'] / max(1, n_pre):.1f}% |",
        f"| Bỏ sót (`missed`) | {res['missed']} | {100.0 * res['missed'] / max(1, n_ed):.1f}% (trên GT đã sửa) |",
        "",
        "## Chi tiết theo từng track",
        "",
        "| Pre ID | Edited ID | Lớp | Kết quả | Điểm khớp |",
        "| --- | --- | --- | --- | ---: |",
    ]
    for d in res["details"]:
        lines.append(
            f"| {d['pre_id'] if d['pre_id'] is not None else '—'} | "
            f"{d['ed_id'] if d['ed_id'] is not None else '—'} | "
            f"`{d['label']}` | **{d['status']}** | {d['score']:.3f} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pre", type=Path, required=True, help="File XML pre-label")
    ap.add_argument("--edited", type=Path, required=True, help="File XML đã sửa tay")
    ap.add_argument("--out", type=Path, default=None, help="File Markdown lưu báo cáo")
    args = ap.parse_args()

    pre_tr, _ = load_cvat_video_xml(args.pre)
    ed_tr, _ = load_cvat_video_xml(args.edited)
    res = evaluate_prelabel(pre_tr, ed_tr)
    md = format_md(res, args.pre.name, args.edited.name)
    print(md)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
