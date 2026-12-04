"""Kiểm chứng bộ công thức đo lường bằng ví dụ tính tay nhỏ (Mục 11 Lab Day 20).

Xác minh trước khi chạy trên dữ liệu thật:
  1. Box IoU & Polygon IoU
  2. Polyline mean bidirectional distance (px)
  3. Precision / Recall / F1
  4. Cohen's kappa (so với kết quả tính tay chính xác)
  5. Đếm Flicker (QCV-22) & ID switch (QCV-21)
  6. Đánh giá Pre-label (accept / edit / delete / missed)

Chạy:
  python code/test_metrics.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_tracks import check_tracks, count_track_flickers
from cvat_video_io import FrameShape, Track, expand_track_interpolation
from iaa_video import box_iou, cohen_kappa, compare_pair, polygon_iou, polyline_mean_distance, prf1
from prelabel_eval import evaluate_prelabel


def assert_close(actual: float, expected: float, tol: float = 1e-4, msg: str = "") -> None:
    if not math.isclose(actual, expected, abs_tol=tol):
        raise AssertionError(f"{msg}: actual={actual} != expected={expected}")


def test_geometry() -> None:
    # Hai hộp 10x10 chồng nhau 5x10 -> inter=50, union=150 -> IoU = 1/3
    assert_close(box_iou((0, 0, 10, 10), (5, 0, 15, 10)), 1.0 / 3.0, 1e-4, "box_iou")
    assert_close(box_iou((0, 0, 10, 10), (20, 20, 30, 30)), 0.0, 1e-6, "box_iou disjoint")

    # Polygon vuông 100x100 dịch 50px -> IoU ~ 1/3
    sq1 = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)]
    sq2 = [(50.0, 0.0), (150.0, 0.0), (150.0, 100.0), (50.0, 100.0)]
    assert_close(polygon_iou(sq1, sq2), 1.0 / 3.0, 0.03, "polygon_iou")

    # Hai đường thẳng song song cách nhau đúng 4 px -> khoảng cách TB = 4.0 px
    l1 = [(100.0, 700.0), (100.0, 500.0)]
    l2 = [(104.0, 700.0), (104.0, 500.0)]
    assert_close(polyline_mean_distance(l1, l2), 4.0, 0.05, "polyline_dist")


def test_f1_and_kappa() -> None:
    # Ví dụ tính tay: TP=8, FP=2, FN=6 -> P=0.8, R=8/14=0.5714, F1=16/24=2/3
    p, r, f1 = prf1(8, 2, 6)
    assert_close(p, 0.8, 1e-4, "precision")
    assert_close(r, 8.0 / 14.0, 1e-4, "recall")
    assert_close(f1, 2.0 / 3.0, 1e-4, "f1")

    # Ví dụ Cohen's kappa tính tay:
    # 10 mẫu: (red,red)*4, (green,green)*4, (red,green)*1, (green,red)*1
    # po = 8/10 = 0.8; c1={red:5, green:5}, c2={red:5, green:5} -> pe = 0.5*0.5 + 0.5*0.5 = 0.5
    # kappa = (0.8 - 0.5) / (1 - 0.5) = 0.6
    y1 = ["red"] * 4 + ["green"] * 4 + ["red", "green"]
    y2 = ["red"] * 4 + ["green"] * 4 + ["green", "red"]
    k = cohen_kappa(y1, y2)
    assert k is not None
    assert_close(k, 0.6, 1e-6, "cohen_kappa")


def test_flicker_and_id_switch() -> None:
    # Chuỗi màu đèn: red, green, red, red, green, red -> 2 lần flicker (f1 và f4)
    colors = ["red", "green", "red", "red", "green", "red"]
    tr = Track(track_id=1, label="traffic_light")
    for f, c in enumerate(colors):
        tr.shapes[f] = FrameShape(frame=f, shape_type="box", box=(10, 10, 30, 50), attrs={"color": c})
    fl = count_track_flickers(tr)
    assert len(fl) == 2, f"Expected 2 flickers, got {len(fl)}"

    # Kiểm tra ID switch chéo giữa 2 annotator:
    # A giữ track_id=0 suốt f0..f3; B dùng track_id=0 ở f0..f1 rồi nhảy sang track_id=1 ở f2..f3 -> 1 ID switch
    ta = [Track(track_id=0, label="traffic_light")]
    for f in range(4):
        ta[0].shapes[f] = FrameShape(frame=f, shape_type="box", box=(100, 100, 130, 160), attrs={"color": "green"})

    tb0 = Track(track_id=0, label="traffic_light")
    tb1 = Track(track_id=1, label="traffic_light")
    for f in (0, 1):
        tb0.shapes[f] = FrameShape(frame=f, shape_type="box", box=(100, 100, 130, 160), attrs={"color": "green"})
    for f in (2, 3):
        tb1.shapes[f] = FrameShape(frame=f, shape_type="box", box=(100, 100, 130, 160), attrs={"color": "green"})

    res = compare_pair(ta, [tb0, tb1])
    assert_close(res["overall"]["f1"], 1.0, 1e-6, "pair_f1")
    assert res["id_switches"] == 1, f"Expected 1 ID switch, got {res['id_switches']}"


def test_interpolation_and_prelabel_eval() -> None:
    # Keyframe f0 và f4, đóng tại f5 (outside=1) -> phải nội suy đủ 5 frame f0..f4
    tr = Track(track_id=0, label="traffic_sign")
    tr.shapes[0] = FrameShape(frame=0, shape_type="box", box=(100, 100, 140, 140), attrs={"group": "warning"})
    tr.shapes[4] = FrameShape(frame=4, shape_type="box", box=(140, 100, 180, 140), attrs={"group": "warning"})
    tr.shapes[5] = FrameShape(frame=5, shape_type="box", outside=True, box=(140, 100, 180, 140), attrs={"group": "warning"})
    ex = expand_track_interpolation(tr, num_frames=10)
    assert ex.visible_frames() == [0, 1, 2, 3, 4], f"Unexpected frames: {ex.visible_frames()}"
    assert_close(ex.shapes[2].box[0], 120.0, 1e-4, "lerp xtl")

    # Test prelabel_eval: 1 accept, 1 edit (đổi màu), 1 delete, 1 missed
    pre_ok = expand_track_interpolation(tr, num_frames=10)
    pre_edit = Track(track_id=1, label="traffic_light")
    ed_edit = Track(track_id=10, label="traffic_light")
    for f in range(5):
        pre_edit.shapes[f] = FrameShape(frame=f, shape_type="box", box=(500, 100, 530, 160), attrs={"color": "unknown"})
        ed_edit.shapes[f] = FrameShape(frame=f, shape_type="box", box=(500, 100, 530, 160), attrs={"color": "red"})
    pre_del = Track(track_id=2, label="traffic_sign")
    for f in range(3):
        pre_del.shapes[f] = FrameShape(frame=f, shape_type="box", box=(900, 300, 940, 340), attrs={"group": "other"})
    ed_miss = Track(track_id=11, label="traffic_sign")
    for f in range(3):
        ed_miss.shapes[f] = FrameShape(frame=f, shape_type="box", box=(200, 250, 240, 290), attrs={"group": "prohibitory"})

    ev = evaluate_prelabel([pre_ok, pre_edit, pre_del], [pre_ok, ed_edit, ed_miss])
    assert ev["accept"] == 1 and ev["edit"] == 1 and ev["delete"] == 1 and ev["missed"] == 1, ev

    # Test check_tracks bắt polyline ngược chiều (y0 < y1)
    bad_lane = Track(track_id=9, label="lane")
    bad_lane.shapes[0] = FrameShape(frame=0, shape_type="polyline", points=[(600.0, 400.0), (500.0, 700.0)])
    bad_lane.shapes[1] = FrameShape(frame=1, shape_type="polyline", points=[(600.0, 400.0), (500.0, 700.0)])
    qc = check_tracks([bad_lane])
    assert qc["code_counts"].get("QC1-04", 0) == 1, qc


def main() -> int:
    test_geometry()
    test_f1_and_kappa()
    test_flicker_and_id_switch()
    test_interpolation_and_prelabel_eval()
    print("[PASS] Tất cả kiểm chứng công thức (IoU, Polyline px, F1, Cohen's kappa, Flicker, ID switch, Pre-label eval, Track QC) đều đúng 100%!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
