"""Pre-label video Road v2.0 tốc độ cao (hoàn toàn offline) -> XML `CVAT for video 1.1`.

Kết hợp 3 mô hình đã cài sẵn tại `D:\\VinAI\\day08\\models\\` trên GPU RTX 2050 (tuyệt đối không tải thêm):
  1. `yolo26s.pt` (COCO, imgsz=1280): phát hiện `traffic_light`, `stop sign`, và xe/người (chỉ dùng để né điểm prompt
     và đánh dấu `occluded`, tuyệt đối KHÔNG xuất nhãn xe/người).
  2. `yoloe-26s-seg.pt` + text PE cục bộ (`models/yoloe_road_pe.pt` từ `mobileclip2_b.ts`, imgsz=1280): phát hiện biển
     báo `traffic_sign` open-vocabulary và `lane marking`.
  3. `sam2.1_b.pt` (point-prompted trên keyframe mặt đường): tách mặt đường `drivable` (polygon 10–16 đỉnh, tự lấp lỗ
     dưới xe theo đúng Road v2.0) và trích mép đường `road_curb` (trái/phải, đi từ gần xe ra xa).
  4. Hậu xử lý & Tracking đa frame:
     - Trích `lane` sạch trong lòng mặt đường `drivable` (kết hợp mask `lane marking` của YOLOE + lọc vạch sơn),
       luôn đi từ dưới lên trên (`QC1-04`), không vẽ vượt đường chân trời mặt đường.
     - Phân loại màu đèn HSV + làm mượt đa số theo thời gian (0 flicker `QCV-22`).
     - Tracking IoU + khoảng cách tâm xuyên suốt 20 frame (nối khoảng che 1–2 frame với `occluded=1`).
     - Keyframe thông minh + đóng track bằng `outside="1"` (`QCV-24`), xuất ảnh preview 2x2 kiểm mắt.

Ví dụ:
  python code/prelabel_video.py --frames ../frames --clips c03 c01 c02 c04 --team vtv24 --out-dir prelabel_out
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_video_io import FrameShape, Point, Track, write_cvat_video_xml
from iaa_video import box_iou

DEFAULT_MODELS_DIR = Path(r"D:\VinAI\day08\models")
VEHICLE_COCO = {"car", "motorcycle", "bus", "truck", "bicycle", "person"}


# --------------------------------------------------------------------------- Tiện ích thuộc tính & hình học
def classify_traffic_light_color(img_bgr: np.ndarray, box: Tuple[float, float, float, float]) -> str:
    h_img, w_img = img_bgr.shape[:2]
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w_img, x2), min(h_img, y2)
    if x2 - x1 < 4 or y2 - y1 < 6:
        return "unknown"
    crop = img_bgr[y1:y2, x1:x2]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    ch, cw = crop.shape[:2]

    h_chan, s_chan, v_chan = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    bright = (v_chan > 135) & (s_chan > 65)

    red_mask = bright & ((h_chan <= 12) | (h_chan >= 165))
    yellow_mask = bright & (h_chan >= 15) & (h_chan <= 36)
    green_mask = bright & (h_chan >= 42) & (h_chan <= 95)

    if ch >= cw:
        top = slice(0, max(1, int(0.42 * ch)))
        mid = slice(int(0.28 * ch), max(2, int(0.72 * ch)))
        bot = slice(int(0.55 * ch), ch)
        scores = {
            "red": float(red_mask[top, :].sum()) * 1.25 + float(red_mask.sum()) * 0.25,
            "yellow": float(yellow_mask[mid, :].sum()) * 1.15 + float(yellow_mask.sum()) * 0.2,
            "green": float(green_mask[bot, :].sum()) * 1.25 + float(green_mask.sum()) * 0.25,
        }
    else:
        scores = {
            "red": float(red_mask.sum()),
            "yellow": float(yellow_mask.sum()),
            "green": float(green_mask.sum()),
        }

    best_color, best_val = max(scores.items(), key=lambda kv: kv[1])
    min_pixels = max(2.0, 0.012 * ch * cw)
    return best_color if best_val >= min_pixels else "unknown"


def classify_traffic_sign_group(
    img_bgr: np.ndarray, box: Tuple[float, float, float, float], is_stop: bool = False
) -> str:
    if is_stop:
        return "prohibitory"
    h_img, w_img = img_bgr.shape[:2]
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w_img, x2), min(h_img, y2)
    if x2 - x1 < 6 or y2 - y1 < 6:
        return "other"
    crop = img_bgr[y1:y2, x1:x2]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h_c, s_c, v_c = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    total = float(crop.shape[0] * crop.shape[1])
    sat = (s_c > 70) & (v_c > 55)

    r_ratio = float((sat & ((h_c <= 11) | (h_c >= 166))).sum()) / total
    y_ratio = float((sat & (h_c >= 14) & (h_c <= 36)).sum()) / total
    b_ratio = float((sat & (h_c >= 95) & (h_c <= 135)).sum()) / total
    aspect = (x2 - x1) / max(1.0, (y2 - y1))

    if r_ratio >= 0.14 and r_ratio >= y_ratio:
        return "prohibitory"
    if y_ratio >= 0.15 and y_ratio > b_ratio:
        return "warning"
    if b_ratio >= 0.18:
        return "information" if (aspect > 1.25 or aspect < 0.78) else "mandatory"
    return "other"


def nms_boxes(
    dets: List[Tuple[Tuple[float, float, float, float], float, Dict[str, str]]],
    iou_thr: float = 0.45,
) -> List[Tuple[Tuple[float, float, float, float], float, Dict[str, str]]]:
    dets_sorted = sorted(dets, key=lambda d: d[1], reverse=True)
    kept: List[Tuple[Tuple[float, float, float, float], float, Dict[str, str]]] = []
    for d in dets_sorted:
        if all(box_iou(d[0], k[0]) < iou_thr for k in kept):
            kept.append(d)
    return kept


def point_in_any_box(x: float, y: float, boxes: Sequence[Tuple[float, float, float, float]], pad: float = 8.0) -> bool:
    for x1, y1, x2, y2 in boxes:
        if (x1 - pad) <= x <= (x2 + pad) and (y1 - pad) <= y <= (y2 + pad):
            return True
    return False


def segment_drivable_with_sam(
    sam_model,
    img_bgr: np.ndarray,
    veh_boxes: Sequence[Tuple[float, float, float, float]],
    device: str,
) -> Optional[np.ndarray]:
    """Dùng SAM2.1 cục bộ (prompt điểm trên mặt đường trống phía dưới + điểm âm bầu trời) để tách `drivable`."""
    h, w = img_bgr.shape[:2]
    cand_pos = [
        (0.50 * w, 0.90 * h),
        (0.36 * w, 0.88 * h),
        (0.64 * w, 0.88 * h),
        (0.50 * w, 0.78 * h),
        (0.28 * w, 0.92 * h),
        (0.72 * w, 0.92 * h),
    ]
    pos_pts = [[int(x), int(y)] for (x, y) in cand_pos if not point_in_any_box(x, y, veh_boxes, pad=10.0)][:3]
    if not pos_pts:
        pos_pts = [[int(0.50 * w), int(0.95 * h)]]

    neg_pts = [
        [int(0.50 * w), int(0.14 * h)],
        [int(0.12 * w), int(0.22 * h)],
        [int(0.88 * w), int(0.22 * h)],
    ]
    pts = pos_pts + neg_pts
    labs = [1] * len(pos_pts) + [0] * len(neg_pts)

    res = sam_model.predict(img_bgr, points=pts, labels=labs, device=device, verbose=False)[0]
    if res.masks is None or len(res.masks.data) == 0:
        return None

    # Chọn mask mặt đường hợp lý nhất (nằm nửa dưới, không tràn lên trời)
    best_mask = None
    best_score = -1.0
    for k in range(len(res.masks.data)):
        m = (res.masks.data[k].detach().cpu().numpy() > 0.5).astype(np.uint8)
        if m.shape != (h, w):
            m = cv2.resize(m, (w, h), interpolation=cv2.INTER_NEAREST)
        area_frac = float(m.mean())
        if area_frac < 0.06 or area_frac > 0.58:
            continue
        ys = np.where(m.any(axis=1))[0]
        if len(ys) == 0:
            continue
        if ys.min() < 0.34 * h or ys.max() < 0.80 * h:
            continue
        # Ưu tiên mask rộng nhưng nằm gọn trong nửa dưới
        upper_leak = float(m[: int(0.45 * h), :].mean())
        sc = area_frac - 3.0 * upper_leak
        if sc > best_score:
            best_score = sc
            best_mask = m
    return best_mask


def extract_drivable_polygon_and_curbs(
    road_mask: Optional[np.ndarray],
    w: int,
    h: int,
) -> Tuple[Optional[List[Point]], Optional[List[Point]], Optional[List[Point]], Optional[np.ndarray]]:
    """Từ mask nhị phân mặt đường -> (drivable_poly, left_curb, right_curb, filled_mask)."""
    if road_mask is None or road_mask.sum() < 0.04 * w * h:
        return None, None, None, None

    mask = (road_mask > 0).astype(np.uint8)
    mask[: int(0.44 * h), :] = 0  # cắt an toàn trên đường chân trời
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None, None, None, None

    best_cnt = None
    best_area = 0.0
    for c in contours:
        area = cv2.contourArea(c)
        if area > best_area and c[:, 0, 1].max() > 0.78 * h:
            best_area = area
            best_cnt = c
    if best_cnt is None or best_area < 0.045 * w * h:
        return None, None, None, None

    # Lấp hoàn toàn các lỗ bên trong (quy tắc Road v2.0: không khoét lỗ quanh xe)
    filled = np.zeros((h, w), dtype=np.uint8)
    cv2.drawContours(filled, [best_cnt], -1, 1, thickness=cv2.FILLED)

    peri = cv2.arcLength(best_cnt, True)
    approx = best_cnt
    for eps_ratio in (0.008, 0.011, 0.015, 0.020, 0.026):
        cand = cv2.approxPolyDP(best_cnt, eps_ratio * peri, True)
        if 7 <= len(cand) <= 16:
            approx = cand
            break
        approx = cand

    poly: List[Point] = [(float(p[0][0]), float(p[0][1])) for p in approx]

    # Trích mép trái & phải làm road_curb (từ dưới lên trên -> QC1-04)
    ys_all = np.where(filled.any(axis=1))[0]
    y_min, y_max = int(ys_all.min()), int(ys_all.max())
    y_top = max(y_min + 14, int(y_min + 0.14 * (y_max - y_min)))
    y_bot = min(h - 8, y_max - 4)
    sample_ys = np.linspace(y_bot, y_top, 6).astype(int)

    left_pts: List[Point] = []
    right_pts: List[Point] = []
    for y in sample_ys:
        xs = np.where(filled[y] > 0)[0]
        if len(xs) < 60:
            continue
        lx, rx = float(xs[0]), float(xs[-1])
        if lx > 20.0:
            left_pts.append((lx, float(y)))
        if rx < w - 20.0:
            right_pts.append((rx, float(y)))

    left_curb = left_pts if len(left_pts) >= 3 else None
    right_curb = right_pts if len(right_pts) >= 3 else None
    return poly, left_curb, right_curb, filled


def extract_lane_polylines(
    img_bgr: np.ndarray,
    filled_road: Optional[np.ndarray],
    yoloe_lane_mask: Optional[np.ndarray],
    vehicle_boxes: Sequence[Tuple[float, float, float, float]],
) -> List[Tuple[List[Point], Dict[str, str], bool]]:
    """Tách vạch làn CHỈ nằm gọn trong lòng mặt đường `drivable` (chặn tuyệt đối vẽ lên cây/nhà)."""
    h, w = img_bgr.shape[:2]
    if filled_road is None or filled_road.sum() < 0.04 * w * h:
        return []

    ys_road = np.where(filled_road.any(axis=1))[0]
    y_road_top = max(int(0.56 * h), int(ys_road.min()) + 20)

    # Co mặt đường vào trong để tránh lấy nhầm sơn bó vỉa đỏ-trắng ở mép đường
    erode_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (39, 17))
    roi = cv2.erode(filled_road, erode_k)
    roi[:y_road_top, :] = 0
    roi[int(0.97 * h) :, :] = 0

    veh_mask = np.zeros((h, w), dtype=np.uint8)
    for x1, y1, x2, y2 in vehicle_boxes:
        cv2.rectangle(
            veh_mask,
            (max(0, int(x1) - 6), max(0, int(y1) - 6)),
            (min(w, int(x2) + 6), min(h, int(y2) + 6)),
            1,
            -1,
        )
    clean_roi = roi & (1 - veh_mask)

    hls = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HLS)
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    local_bg = cv2.GaussianBlur(gray, (31, 31), 0)
    bright_diff = (gray.astype(np.int16) - local_bg.astype(np.int16)) > 26
    white_m = ((hls[:, :, 1] > 175) & (hls[:, :, 2] < 55) & bright_diff).astype(np.uint8)
    yellow_m = (
        (hsv[:, :, 0] >= 15) & (hsv[:, :, 0] <= 36) & (hsv[:, :, 1] > 80) & (hsv[:, :, 2] > 130)
    ).astype(np.uint8)

    paint = (white_m | yellow_m) & clean_roi
    if yoloe_lane_mask is not None:
        paint = (paint | ((yoloe_lane_mask > 0).astype(np.uint8) & clean_roi))
    paint_u8 = cv2.morphologyEx(paint * 255, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

    lines = cv2.HoughLinesP(paint_u8, rho=2, theta=np.pi / 180, threshold=30, minLineLength=38, maxLineGap=40)
    if lines is None:
        return []

    left_segs: List[Tuple[float, float, float, float, float]] = []
    right_segs: List[Tuple[float, float, float, float, float]] = []
    cx = 0.5 * w

    for seg in lines.reshape(-1, 4):
        x1, y1, x2, y2 = [float(v) for v in seg]
        if y1 < y2:
            x1, y1, x2, y2 = x2, y2, x1, y1
        dy = y1 - y2
        dx = x2 - x1
        if dy < 22:
            continue
        slope_x_per_y = dx / dy
        if abs(slope_x_per_y) > 1.85:
            continue
        x_bot = x1 + (h - y1) * (-slope_x_per_y)
        length = math.hypot(dx, dy)
        if slope_x_per_y > 0.16 and 0.0 * w <= x_bot <= cx + 0.05 * w:
            left_segs.append((x1, y1, x2, y2, length))
        elif slope_x_per_y < -0.16 and cx - 0.05 * w <= x_bot <= 1.0 * w:
            right_segs.append((x1, y1, x2, y2, length))

    out: List[Tuple[List[Point], Dict[str, str], bool]] = []
    for pos, segs in [("L1", left_segs), ("R1", right_segs)]:
        if not segs:
            continue
        ys_fit, xs_fit, ws_fit = [], [], []
        y_lo, y_hi = 0.0, float(h)
        total_len = 0.0
        for x1, y1, x2, y2, ln in segs:
            ys_fit.extend([y1, y2])
            xs_fit.extend([x1, x2])
            ws_fit.extend([ln, ln])
            y_lo = max(y_lo, y1)
            y_hi = min(y_hi, y2)
            total_len += ln
        if total_len < 75.0 or (y_lo - y_hi) < 42.0:
            continue
        coef = np.polyfit(np.array(ys_fit), np.array(xs_fit), 1, w=np.array(ws_fit))
        a, b = float(coef[0]), float(coef[1])

        ys_sample = np.linspace(min(h - 6.0, y_lo), max(float(y_road_top), y_hi), 5)
        pts: List[Point] = []
        yel_hits = wht_hits = occ_hits = 0
        for y in ys_sample:
            x = max(4.0, min(w - 4.0, a * y + b))
            pts.append((float(x), float(y)))
            xi, yi = int(round(x)), int(round(y))
            if yellow_m[max(0, yi - 4) : min(h, yi + 5), max(0, xi - 4) : min(w, xi + 5)].any():
                yel_hits += 1
            elif white_m[max(0, yi - 4) : min(h, yi + 5), max(0, xi - 4) : min(w, xi + 5)].any():
                wht_hits += 1
            if veh_mask[yi, xi] > 0:
                occ_hits += 1

        ys_dense = np.linspace(pts[0][1], pts[-1][1], 24)
        covered = 0
        for y in ys_dense:
            x = int(round(max(2.0, min(w - 2.0, a * y + b))))
            yi = int(round(y))
            if paint_u8[max(0, yi - 3) : min(h, yi + 4), max(0, x - 4) : min(w, x + 5)].any():
                covered += 1
        cov_ratio = covered / len(ys_dense)
        if cov_ratio < 0.25:
            continue
        style = "solid" if cov_ratio >= 0.62 else "dashed"
        color = "yellow" if yel_hits > wht_hits else "white"
        attrs = {"position": pos, "style": style, "color": color, "kind": "single"}
        out.append((pts, attrs, occ_hits > 0))
    return out


# --------------------------------------------------------------------------- Multi-frame Tracker cho Box
class BoxTrackBuilder:
    def __init__(self, track_id: int, label: str):
        self.track_id = track_id
        self.label = label
        self.frames: Dict[int, Tuple[Tuple[float, float, float, float], Dict[str, str], bool]] = {}
        self.last_frame = -1
        self.last_box: Tuple[float, float, float, float] = (0, 0, 0, 0)

    def add(
        self, frame: int, box: Tuple[float, float, float, float], attrs: Dict[str, str], occluded: bool = False
    ) -> None:
        self.frames[frame] = (box, dict(attrs), occluded)
        self.last_frame = frame
        self.last_box = box


def track_boxes_over_clip(
    per_frame_dets: Dict[int, List[Tuple[Tuple[float, float, float, float], float, Dict[str, str]]]],
    label: str,
    start_tid: int,
    num_frames: int,
    max_gap: int = 2,
    min_track_len: int = 2,
) -> Tuple[List[Track], int]:
    active: List[BoxTrackBuilder] = []
    finished: List[BoxTrackBuilder] = []
    next_tid = start_tid

    for f in range(num_frames):
        dets = per_frame_dets.get(f, [])
        still_active: List[BoxTrackBuilder] = []
        for tr in active:
            if f - tr.last_frame <= max_gap + 1:
                still_active.append(tr)
            else:
                finished.append(tr)
        active = still_active

        cands: List[Tuple[float, int, int]] = []
        for it, tr in enumerate(active):
            bx_t = tr.last_box
            cx_t, cy_t = 0.5 * (bx_t[0] + bx_t[2]), 0.5 * (bx_t[1] + bx_t[3])
            diag_t = max(25.0, math.hypot(bx_t[2] - bx_t[0], bx_t[3] - bx_t[1]))
            gap = f - tr.last_frame
            for idet, (bx_d, _, _) in enumerate(dets):
                iou = box_iou(bx_t, bx_d)
                cx_d, cy_d = 0.5 * (bx_d[0] + bx_d[2]), 0.5 * (bx_d[1] + bx_d[3])
                cdist = math.hypot(cx_d - cx_t, cy_d - cy_t) / (diag_t * (1.0 + 0.5 * gap))
                if iou >= 0.18 or cdist <= 1.35:
                    score = iou + max(0.0, 1.0 - cdist / 1.5) * 0.4
                    cands.append((score, it, idet))

        cands.sort(key=lambda x: x[0], reverse=True)
        used_t, used_d = set(), set()
        for _, it, idet in cands:
            if it in used_t or idet in used_d:
                continue
            used_t.add(it)
            used_d.add(idet)
            bx_d, _, attrs_d = dets[idet]
            active[it].add(f, bx_d, attrs_d, occluded=False)

        for idet, (bx_d, _, attrs_d) in enumerate(dets):
            if idet not in used_d:
                tb = BoxTrackBuilder(next_tid, label)
                next_tid += 1
                tb.add(f, bx_d, attrs_d, occluded=False)
                active.append(tb)

    all_builders = finished + active
    out_tracks: List[Track] = []

    for tb in all_builders:
        obs_frames = sorted(tb.frames.keys())
        if len(obs_frames) < min_track_len:
            continue

        filled: Dict[int, Tuple[Tuple[float, float, float, float], Dict[str, str], bool]] = {}
        for idx, f0 in enumerate(obs_frames):
            filled[f0] = tb.frames[f0]
            if idx + 1 < len(obs_frames):
                f1 = obs_frames[idx + 1]
                if 1 < f1 - f0 <= max_gap + 1:
                    b0, a0, _ = tb.frames[f0]
                    b1, _, _ = tb.frames[f1]
                    for fm in range(f0 + 1, f1):
                        t = (fm - f0) / float(f1 - f0)
                        bm = tuple(b0[k] + (b1[k] - b0[k]) * t for k in range(4))
                        filled[fm] = (bm, dict(a0), True)  # type: ignore[arg-type]

        all_f = sorted(filled.keys())
        if label == "traffic_light":
            colors = [filled[f][1].get("color", "unknown") for f in all_f if filled[f][1].get("color") != "unknown"]
            mode_c = Counter(colors).most_common(1)[0][0] if colors else "unknown"
            for f in all_f:
                filled[f][1]["color"] = mode_c
        elif label == "traffic_sign":
            groups = [filled[f][1].get("group", "other") for f in all_f if filled[f][1].get("group") != "other"]
            mode_g = Counter(groups).most_common(1)[0][0] if groups else "other"
            for f in all_f:
                filled[f][1]["group"] = mode_g

        tr = Track(track_id=tb.track_id, label=label, source="file")
        kf_set = {all_f[0], all_f[-1]}
        for f in all_f:
            if (f - all_f[0]) % 4 == 0 or filled[f][2]:
                kf_set.add(f)

        for f in sorted(kf_set):
            bx, attrs, occ = filled[f]
            tr.shapes[f] = FrameShape(
                frame=f,
                shape_type="box",
                outside=False,
                occluded=occ,
                keyframe=True,
                box=bx,
                attrs=attrs,
            )
        if all_f[-1] < num_frames - 1:
            bx_last, attrs_last, _ = filled[all_f[-1]]
            tr.shapes[all_f[-1] + 1] = FrameShape(
                frame=all_f[-1] + 1,
                shape_type="box",
                outside=True,
                occluded=False,
                keyframe=True,
                box=bx_last,
                attrs=attrs_last,
            )
        out_tracks.append(tr)

    return out_tracks, next_tid


def build_geometry_track(
    track_id: int,
    label: str,
    shape_type: str,
    per_frame_geom: Dict[int, Tuple[List[Point], Dict[str, str], bool]],
    num_frames: int,
) -> Optional[Track]:
    frames = sorted(per_frame_geom.keys())
    if len(frames) < 2:
        return None
    tr = Track(track_id=track_id, label=label, source="file")
    for f in frames:
        pts, attrs, occ = per_frame_geom[f]
        tr.shapes[f] = FrameShape(
            frame=f,
            shape_type=shape_type,
            outside=False,
            occluded=occ,
            keyframe=True,
            points=pts,
            attrs=attrs,
        )
    if frames[-1] < num_frames - 1:
        pts_last, attrs_last, _ = per_frame_geom[frames[-1]]
        tr.shapes[frames[-1] + 1] = FrameShape(
            frame=frames[-1] + 1,
            shape_type=shape_type,
            outside=True,
            occluded=False,
            keyframe=True,
            points=pts_last,
            attrs=attrs_last,
        )
    return tr


# --------------------------------------------------------------------------- Vẽ Preview 2x2 để kiểm mắt
def render_preview_grid(
    frame_paths: List[Path],
    tracks: List[Track],
    out_path: Path,
    clip_id: str,
) -> None:
    from cvat_video_io import expand_track_interpolation

    expanded = [expand_track_interpolation(t, num_frames=len(frame_paths)) for t in tracks]
    sample_idx = [0, min(6, len(frame_paths) - 1), min(13, len(frame_paths) - 1), len(frame_paths) - 1]
    tiles = []

    for fi in sample_idx:
        im = cv2.imread(str(frame_paths[fi]))
        overlay = im.copy()
        for tr in expanded:
            sh = tr.shapes.get(fi)
            if sh is None or sh.outside:
                continue
            if sh.shape_type == "polygon" and sh.points:
                pts = np.round(sh.points).astype(np.int32)
                cv2.fillPoly(overlay, [pts], (44, 180, 44))
                cv2.polylines(im, [pts], True, (0, 230, 0), 2)
            elif sh.shape_type == "polyline" and sh.points:
                pts = np.round(sh.points).astype(np.int32)
                col = (0, 225, 255) if tr.label == "lane" else (14, 130, 255)
                cv2.polylines(im, [pts], False, col, 3)
                cv2.circle(im, tuple(pts[0]), 6, (255, 255, 255), -1)
            elif sh.shape_type == "box" and sh.box:
                x1, y1, x2, y2 = [int(round(v)) for v in sh.box]
                col = (40, 40, 240) if tr.label == "traffic_light" else (235, 130, 20)
                cv2.rectangle(im, (x1, y1), (x2, y2), col, 2)
                tag = sh.attrs.get("color") or sh.attrs.get("group") or ""
                prefix = "TL" if tr.label == "traffic_light" else "TS"
                cv2.putText(
                    im,
                    f"#{tr.track_id} {prefix}:{tag}",
                    (x1, max(16, y1 - 5)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    col,
                    2,
                )
        blended = cv2.addWeighted(overlay, 0.25, im, 0.75, 0)
        cv2.rectangle(blended, (8, 8), (220, 38), (0, 0, 0), -1)
        cv2.putText(blended, f"{clip_id} | frame {fi:02d}", (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        tiles.append(cv2.resize(blended, (640, 360)))

    grid = np.vstack([np.hstack([tiles[0], tiles[1]]), np.hstack([tiles[2], tiles[3]])])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), grid, [int(cv2.IMWRITE_JPEG_QUALITY), 88])


# --------------------------------------------------------------------------- Chạy pre-label cho 1 clip
def prelabel_clip(
    clip_dir: Path,
    yolo_model,
    yoloe_model,
    sam_model,
    yoloe_prompts: List[str],
    device: str,
    team: str,
    out_dir: Path,
) -> Dict[str, object]:
    clip_id = clip_dir.name
    frame_paths = sorted(clip_dir.glob("*.jpg"))
    num_frames = len(frame_paths)
    if num_frames == 0:
        raise RuntimeError(f"Không có ảnh JPG trong {clip_dir}")

    t0 = time.time()
    tl_dets: Dict[int, List[Tuple[Tuple[float, float, float, float], float, Dict[str, str]]]] = defaultdict(list)
    ts_dets: Dict[int, List[Tuple[Tuple[float, float, float, float], float, Dict[str, str]]]] = defaultdict(list)
    drivable_frames: Dict[int, Tuple[List[Point], Dict[str, str], bool]] = {}
    left_curb_frames: Dict[int, Tuple[List[Point], Dict[str, str], bool]] = {}
    right_curb_frames: Dict[int, Tuple[List[Point], Dict[str, str], bool]] = {}
    lane_l1_frames: Dict[int, Tuple[List[Point], Dict[str, str], bool]] = {}
    lane_r1_frames: Dict[int, Tuple[List[Point], Dict[str, str], bool]] = {}

    sign_idx = {i for i, p in enumerate(yoloe_prompts) if "sign" in p}
    light_idx = {i for i, p in enumerate(yoloe_prompts) if "light" in p}
    lane_idx = {i for i, p in enumerate(yoloe_prompts) if "lane" in p}

    # Chạy SAM2.1 trên 6 keyframe cách đều (0, 4, 8, 12, 16, 19) -> siêu nhanh & keyframe gọn trong CVAT!
    sam_keyframes = set(range(0, num_frames, 4)) | {num_frames - 1}

    first_im = cv2.imread(str(frame_paths[0]))
    h, w = first_im.shape[:2]

    for fi, fp in enumerate(frame_paths):
        img_bgr = cv2.imread(str(fp))

        # 1. YOLO26s (COCO, imgsz=1280) -> traffic_light, stop sign, vehicles
        r_coco = yolo_model.predict(img_bgr, conf=0.18, imgsz=1280, device=device, verbose=False)[0]
        veh_boxes: List[Tuple[float, float, float, float]] = []
        raw_lights: List[Tuple[Tuple[float, float, float, float], float, Dict[str, str]]] = []
        raw_signs: List[Tuple[Tuple[float, float, float, float], float, Dict[str, str]]] = []

        for b in r_coco.boxes:
            cname = r_coco.names[int(b.cls)]
            conf = float(b.conf)
            x1, y1, x2, y2 = [float(v) for v in b.xyxy[0].tolist()]
            bh = y2 - y1
            if cname in VEHICLE_COCO:
                veh_boxes.append((x1, y1, x2, y2))
            elif cname == "traffic light" and bh >= 8.0 and y2 < 0.70 * h:
                col = classify_traffic_light_color(img_bgr, (x1, y1, x2, y2))
                raw_lights.append(
                    ((x1, y1, x2, y2), conf, {"color": col, "type": "vehicle", "facing": "front", "edge_zone": "false"})
                )
            elif cname == "stop sign" and bh >= 10.0 and y2 < 0.75 * h:
                raw_signs.append(
                    ((x1, y1, x2, y2), conf, {"group": "prohibitory", "facing": "front", "edge_zone": "false"})
                )

        # 2. YOLOE-26s-seg (imgsz=1280) -> traffic_sign + lane marking + bổ sung traffic_light
        r_oe = yoloe_model.predict(img_bgr, conf=0.18, imgsz=1280, device=device, verbose=False)[0]
        yoloe_lane_mask = np.zeros((h, w), dtype=np.uint8)
        has_masks = r_oe.masks is not None

        for k in range(len(r_oe.boxes)):
            b = r_oe.boxes[k]
            ci = int(b.cls)
            conf = float(b.conf)
            x1, y1, x2, y2 = [float(v) for v in b.xyxy[0].tolist()]
            bw, bh = x2 - x1, y2 - y1
            area = bw * bh

            if ci in sign_idx and conf >= 0.22:
                # Lọc biển quảng cáo khổng lồ hoặc nhiễu mảnh nhỏ
                if (
                    bh >= 12.0
                    and bw >= 10.0
                    and area < 0.045 * w * h
                    and y2 < 0.72 * h
                    and 0.30 <= (bw / max(1.0, bh)) <= 3.0
                ):
                    grp = classify_traffic_sign_group(img_bgr, (x1, y1, x2, y2))
                    raw_signs.append(
                        ((x1, y1, x2, y2), conf, {"group": grp, "facing": "front", "edge_zone": "false"})
                    )
            elif ci in light_idx and conf >= 0.30 and bh >= 10.0 and y2 < 0.68 * h and area < 0.015 * w * h:
                col = classify_traffic_light_color(img_bgr, (x1, y1, x2, y2))
                raw_lights.append(
                    ((x1, y1, x2, y2), conf * 0.9, {"color": col, "type": "vehicle", "facing": "front", "edge_zone": "false"})
                )
            elif ci in lane_idx and has_masks and conf >= 0.20 and y1 > 0.52 * h:
                m_xy = r_oe.masks.xy[k]
                if len(m_xy) >= 3:
                    cv2.fillPoly(yoloe_lane_mask, [np.round(m_xy).astype(np.int32)], 1)

        tl_dets[fi] = nms_boxes(raw_lights, iou_thr=0.45)
        ts_dets[fi] = nms_boxes(raw_signs, iou_thr=0.45)

        # 3. SAM2.1 trên keyframe -> drivable polygon + road_curb + lane sạch trong lòng mặt đường
        if fi in sam_keyframes:
            sam_road = segment_drivable_with_sam(sam_model, img_bgr, veh_boxes, device)
            poly, lcurb, rcurb, filled_road = extract_drivable_polygon_and_curbs(sam_road, w, h)
            if poly is not None:
                drivable_frames[fi] = (poly, {"area_type": "direct"}, False)
            if lcurb is not None:
                left_curb_frames[fi] = (lcurb, {}, False)
            if rcurb is not None:
                right_curb_frames[fi] = (rcurb, {}, False)

            for pts, lattrs, occ in extract_lane_polylines(img_bgr, filled_road, yoloe_lane_mask, veh_boxes):
                if lattrs["position"] == "L1":
                    lane_l1_frames[fi] = (pts, lattrs, occ)
                elif lattrs["position"] == "R1":
                    lane_r1_frames[fi] = (pts, lattrs, occ)

    # 4. Gom thành danh sách CVAT Track
    tracks: List[Track] = []
    tid = 0

    for label, stype, fdict in [
        ("drivable", "polygon", drivable_frames),
        ("road_curb", "polyline", left_curb_frames),
        ("road_curb", "polyline", right_curb_frames),
        ("lane", "polyline", lane_l1_frames),
        ("lane", "polyline", lane_r1_frames),
    ]:
        if label == "lane" and fdict:
            st_mode = Counter(v[1]["style"] for v in fdict.values()).most_common(1)[0][0]
            cl_mode = Counter(v[1]["color"] for v in fdict.values()).most_common(1)[0][0]
            for fk in fdict:
                fdict[fk][1]["style"] = st_mode
                fdict[fk][1]["color"] = cl_mode
        tr = build_geometry_track(tid, label, stype, fdict, num_frames=num_frames)
        if tr is not None:
            tracks.append(tr)
            tid += 1

    tl_tracks, tid = track_boxes_over_clip(tl_dets, "traffic_light", tid, num_frames=num_frames)
    ts_tracks, tid = track_boxes_over_clip(ts_dets, "traffic_sign", tid, num_frames=num_frames)
    tracks.extend(tl_tracks)
    tracks.extend(ts_tracks)

    xml_path = out_dir / f"{team}_{clip_id}_prelabel.xml"
    write_cvat_video_xml(
        tracks,
        xml_path,
        num_frames=num_frames,
        width=w,
        height=h,
        task_name=f"{team}_{clip_id}",
    )
    prev_path = out_dir / "previews" / f"{team}_{clip_id}_preview.jpg"
    render_preview_grid(frame_paths, tracks, prev_path, clip_id)

    elapsed = time.time() - t0
    cls_counts = Counter(t.label for t in tracks)
    return {
        "clip_id": clip_id,
        "xml": str(xml_path),
        "preview": str(prev_path),
        "n_tracks": len(tracks),
        "by_class": dict(cls_counts),
        "elapsed_s": round(elapsed, 2),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frames", type=Path, default=Path("../frames"))
    ap.add_argument("--clips", nargs="+", default=["c03", "c01", "c02", "c04"])
    ap.add_argument("--team", default="vtv24")
    ap.add_argument("--out-dir", type=Path, default=Path("prelabel_out"))
    ap.add_argument("--yolo-weights", type=Path, default=DEFAULT_MODELS_DIR / "yolo26s.pt")
    ap.add_argument("--yoloe-weights", type=Path, default=DEFAULT_MODELS_DIR / "yoloe-26s-seg.pt")
    ap.add_argument("--sam-weights", type=Path, default=DEFAULT_MODELS_DIR / "sam2.1_b.pt")
    ap.add_argument("--pe-path", type=Path, default=Path("models/yoloe_road_pe.pt"))
    args = ap.parse_args()

    os.environ.setdefault("YOLO_CONFIG_DIR", str(Path(tempfile.gettempdir()) / "yolo_cfg_day20"))
    os.environ["HF_HUB_OFFLINE"] = "1"

    for p in (args.yolo_weights, args.yoloe_weights, args.sam_weights, args.pe_path):
        if not p.exists():
            raise FileNotFoundError(
                f"[OFFLINE GUARD] Thiếu file cục bộ: {p}. Không tự tải xuống mạng!"
            )

    import torch
    import ultralytics.utils.downloads as udl
    from ultralytics import SAM, YOLO, YOLOE

    def block_download(file, *a, **kw):
        p = Path(str(file))
        if p.exists():
            return str(p)
        raise FileNotFoundError(f"[OFFLINE GUARD] Chặn tải mạng cho asset: {file}")

    udl.attempt_download_asset = block_download

    device = "0" if torch.cuda.is_available() else "cpu"
    dev_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"
    print(
        f"[INFO] Device: {dev_name} | YOLO={args.yolo_weights.name} | "
        f"YOLOE={args.yoloe_weights.name} | SAM={args.sam_weights.name}"
    )

    yolo_model = YOLO(str(args.yolo_weights))
    pe_data = torch.load(str(args.pe_path), map_location="cpu", weights_only=True)
    prompts: List[str] = list(pe_data["prompts"])
    pe_tensor = pe_data["pe"]

    yoloe_model = YOLOE(str(args.yoloe_weights))
    yoloe_model.set_classes(prompts, pe_tensor)

    sam_model = SAM(str(args.sam_weights))

    summaries = []
    for cid in args.clips:
        cdir = args.frames / cid
        st = prelabel_clip(cdir, yolo_model, yoloe_model, sam_model, prompts, device, args.team, args.out_dir)
        summaries.append(st)
        print(
            f"[OK] {cid}: {st['n_tracks']} tracks {st['by_class']} "
            f"({st['elapsed_s']}s) -> {Path(st['xml']).name}"
        )

    print("\n--- TÓM TẮT PRE-LABEL ---")
    for s in summaries:
        print(f"  {s['clip_id']}: {s['n_tracks']} tracks | {s['by_class']} | {s['elapsed_s']}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
