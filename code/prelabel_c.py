"""Run YOLOP + YOLOv8n ONNX pre-label inference and generate raw CVAT video 1.1 XMLs."""

from __future__ import annotations

import argparse
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

# COCO class IDs used from YOLOv8n
COCO_TRAFFIC_LIGHT = 9
COCO_STOP_SIGN = 11
COCO_VEHICLE_IDS = {1, 2, 3, 5, 7}  # bicycle, car, motorcycle, bus, truck


def letterbox(img: np.ndarray, new_size: int = 640) -> tuple[np.ndarray, float, int, int]:
    """Resize with unchanged aspect ratio and pad to square new_size x new_size."""
    h, w = img.shape[:2]
    scale = min(new_size / w, new_size / h)
    nw, nh = int(round(w * scale)), int(round(h * scale))
    resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
    pad_x = (new_size - nw) // 2
    pad_y = (new_size - nh) // 2
    canvas = np.full((new_size, new_size, 3), 114, dtype=np.uint8)
    canvas[pad_y : pad_y + nh, pad_x : pad_x + nw] = resized
    return canvas, scale, pad_x, pad_y


def run_yolop(sess: ort.InferenceSession, img_bgr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Run YOLOP ONNX and return (drivable_mask, lane_mask) at original resolution."""
    h, w = img_bgr.shape[:2]
    lb, scale, pad_x, pad_y = letterbox(img_bgr, 640)
    rgb = cv2.cvtColor(lb, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    norm = (rgb - IMAGENET_MEAN) / IMAGENET_STD
    blob = np.transpose(norm, (2, 0, 1))[None, ...].astype(np.float32)

    _, drive_seg, lane_seg = sess.run(None, {"images": blob})
    drive_lb = (drive_seg[0, 1] > drive_seg[0, 0]).astype(np.uint8)
    lane_lb = (lane_seg[0, 1] > lane_seg[0, 0]).astype(np.uint8)

    nh, nw = int(round(h * scale)), int(round(w * scale))
    drive_crop = drive_lb[pad_y : pad_y + nh, pad_x : pad_x + nw]
    lane_crop = lane_lb[pad_y : pad_y + nh, pad_x : pad_x + nw]

    drive_mask = cv2.resize(drive_crop, (w, h), interpolation=cv2.INTER_NEAREST)
    lane_mask = cv2.resize(lane_crop, (w, h), interpolation=cv2.INTER_NEAREST)
    return drive_mask, lane_mask


def run_yolov8(
    sess: ort.InferenceSession, img_bgr: np.ndarray, conf_thresh: float = 0.25
) -> list[tuple[int, float, list[float]]]:
    """Run YOLOv8n ONNX and return [(cls_id, conf, [x1, y1, x2, y2]), ...]."""
    h, w = img_bgr.shape[:2]
    lb, scale, pad_x, pad_y = letterbox(img_bgr, 640)
    rgb = cv2.cvtColor(lb, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    blob = np.transpose(rgb, (2, 0, 1))[None, ...].astype(np.float32)

    out = sess.run(None, {"images": blob})[0][0].T  # (8400, 84)
    boxes_xywh = out[:, :4]
    scores = out[:, 4:]
    cls_ids = np.argmax(scores, axis=1)
    confs = scores[np.arange(len(scores)), cls_ids]

    keep = confs >= conf_thresh
    if not np.any(keep):
        return []

    boxes_xywh = boxes_xywh[keep]
    confs = confs[keep]
    cls_ids = cls_ids[keep]

    x1 = np.clip((boxes_xywh[:, 0] - boxes_xywh[:, 2] / 2 - pad_x) / scale, 0, w - 1)
    y1 = np.clip((boxes_xywh[:, 1] - boxes_xywh[:, 3] / 2 - pad_y) / scale, 0, h - 1)
    x2 = np.clip((boxes_xywh[:, 0] + boxes_xywh[:, 2] / 2 - pad_x) / scale, 0, w - 1)
    y2 = np.clip((boxes_xywh[:, 1] + boxes_xywh[:, 3] / 2 - pad_y) / scale, 0, h - 1)

    boxes_nms = np.stack([x1, y1, x2 - x1, y2 - y1], axis=1).tolist()
    idxs = cv2.dnn.NMSBoxes(boxes_nms, confs.tolist(), conf_thresh, 0.45)
    results: list[tuple[int, float, list[float]]] = []
    if len(idxs) > 0:
        for i in np.array(idxs).flatten():
            results.append((int(cls_ids[i]), float(confs[i]), [float(x1[i]), float(y1[i]), float(x2[i]), float(y2[i])]))
    return results


def classify_light_color(img_bgr: np.ndarray, box: list[float]) -> str:
    """Estimate traffic_light color ('do', 'vang', 'xanh', 'khong_ro') via HSV."""
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    crop = img_bgr[max(0, y1) : max(1, y2), max(0, x1) : max(1, x2)]
    if crop.size == 0:
        return "khong_ro"
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    v = hsv[:, :, 2]
    s = hsv[:, :, 1]
    h = hsv[:, :, 0]
    bright = (v > 140) & (s > 70)
    if not np.any(bright):
        return "khong_ro"
    red_px = np.sum(bright & ((h <= 12) | (h >= 165)))
    yel_px = np.sum(bright & (h >= 15) & (h <= 34))
    grn_px = np.sum(bright & (h >= 40) & (h <= 95))
    counts = {"do": int(red_px), "vang": int(yel_px), "xanh": int(grn_px)}
    best, cnt = max(counts.items(), key=lambda kv: kv[1])
    return best if cnt >= 6 else "khong_ro"


def mask_to_largest_polygon(mask: np.ndarray, min_area: int = 2500) -> list[tuple[float, float]] | None:
    """Extract simplified contour polygon for the main drivable area."""
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < min_area:
        return None
    eps = 0.008 * cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, eps, True)
    pts = [(float(p[0][0]), float(p[0][1])) for p in approx]
    return pts if len(pts) >= 3 else None


def extract_lane_polylines(img_bgr: np.ndarray, lane_mask: np.ndarray) -> list[tuple[list[tuple[float, float]], str]]:
    """Extract candidate lane polylines + rough color ('trang' / 'vang') from YOLOP mask."""
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(lane_mask, connectivity=8)
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    polylines: list[tuple[list[tuple[float, float]], str]] = []

    for lbl in range(1, num_labels):
        area = stats[lbl, cv2.CC_STAT_AREA]
        if area < 180:
            continue
        ys, xs = np.where(labels == lbl)
        if ys.max() - ys.min() < 25:
            continue
        # Sample centerline points at 8 y-slices
        y_bins = np.linspace(ys.min(), ys.max(), 8)
        pts: list[tuple[float, float]] = []
        for i in range(len(y_bins) - 1):
            sel = (ys >= y_bins[i]) & (ys <= y_bins[i + 1])
            if np.any(sel):
                pts.append((float(np.mean(xs[sel])), float(np.mean(ys[sel]))))
        if len(pts) < 2:
            continue
        # Check yellow vs white inside component
        comp_hsv = hsv[ys, xs]
        yel_ratio = np.mean((comp_hsv[:, 0] >= 15) & (comp_hsv[:, 0] <= 35) & (comp_hsv[:, 1] > 60))
        color = "vang" if yel_ratio > 0.25 else "trang"
        polylines.append((pts, color))
    return polylines


def iou(b1: list[float], b2: list[float]) -> float:
    ix1, iy1 = max(b1[0], b2[0]), max(b1[1], b2[1])
    ix2, iy2 = min(b1[2], b2[2]), min(b1[3], b2[3])
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0:
        return 0.0
    a1 = max(0.0, b1[2] - b1[0]) * max(0.0, b1[3] - b1[1])
    a2 = max(0.0, b2[2] - b2[0]) * max(0.0, b2[3] - b2[1])
    return inter / max(1e-6, a1 + a2 - inter)


def fmt_pts(pts: list[tuple[float, float]]) -> str:
    return ";".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def process_clip(
    clip_dir: Path,
    task_name: str,
    yolop_sess: ort.InferenceSession,
    yolo_sess: ort.InferenceSession,
    xml_out: Path,
    preview_out: Path,
) -> dict[str, int]:
    """Run raw pre-label across 20 frames of clip_dir and export CVAT video 1.1 XML."""
    jpgs = sorted(clip_dir.glob("*.jpg"))
    assert len(jpgs) == 20, f"Expected 20 jpgs in {clip_dir}"

    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task_el = ET.SubElement(meta, "task")
    ET.SubElement(task_el, "name").text = task_name
    ET.SubElement(task_el, "size").text = str(len(jpgs))
    ET.SubElement(task_el, "mode").text = "interpolation"

    drivable_track_frames: dict[int, list[tuple[float, float]]] = {}
    box_tracks: list[dict] = []  # {id, label, frames: {fidx: (box, attrs)}}
    lane_tracks: list[dict] = []  # {id, color, frames: {fidx: pts}}
    next_id = 0

    def alloc_id() -> int:
        nonlocal next_id
        tid = next_id
        next_id += 1
        return tid

    rendered_samples: list[np.ndarray] = []
    sample_indices = {0, 4, 9, 14, 19}

    for fidx, jpg_path in enumerate(jpgs):
        img = cv2.imread(str(jpg_path))
        drive_mask, lane_mask = run_yolop(yolop_sess, img)
        dets = run_yolov8(yolo_sess, img, conf_thresh=0.25)

        poly = mask_to_largest_polygon(drive_mask)
        if poly is not None:
            drivable_track_frames[fidx] = poly

        lanes = extract_lane_polylines(img, lane_mask)
        # Match lanes greedily by endpoint proximity
        used_lane = set()
        for pts, color in lanes:
            cx = sum(p[0] for p in pts) / len(pts)
            best_t, best_d = None, 110.0
            for t in lane_tracks:
                if t["id"] in used_lane or (fidx - 1) not in t["frames"]:
                    continue
                prev = t["frames"][fidx - 1]
                pcx = sum(p[0] for p in prev) / len(prev)
                d = abs(cx - pcx)
                if d < best_d:
                    best_d, best_t = d, t
            if best_t is not None:
                best_t["frames"][fidx] = pts
                used_lane.add(best_t["id"])
            else:
                tid = alloc_id()
                lane_tracks.append({"id": tid, "color": color, "frames": {fidx: pts}})
                used_lane.add(tid)

        # Match boxes (traffic_light, stop_sign)
        used_box = set()
        for cls_id, _, box in dets:
            if cls_id == COCO_TRAFFIC_LIGHT:
                lbl = "traffic_light"
                attrs = {"color": classify_light_color(img, box)}
            elif cls_id == COCO_STOP_SIGN:
                lbl = "traffic_sign"
                attrs = {"group": "cam"}
            else:
                continue

            best_t, best_iou = None, 0.25
            for t in box_tracks:
                if t["id"] in used_box or t["label"] != lbl or (fidx - 1) not in t["frames"]:
                    continue
                score = iou(box, t["frames"][fidx - 1][0])
                if score > best_iou:
                    best_iou, best_t = score, t
            if best_t is not None:
                best_t["frames"][fidx] = (box, attrs)
                used_box.add(best_t["id"])
            else:
                tid = alloc_id()
                box_tracks.append({"id": tid, "label": lbl, "frames": {fidx: (box, attrs)}})
                used_box.add(tid)

        if fidx in sample_indices:
            vis = img.copy()
            if poly is not None:
                arr = np.array(poly, dtype=np.int32)
                overlay = vis.copy()
                cv2.fillPoly(overlay, [arr], (0, 200, 80))
                vis = cv2.addWeighted(overlay, 0.28, vis, 0.72, 0)
                cv2.polylines(vis, [arr], True, (0, 255, 100), 2)
            for t in lane_tracks:
                if fidx in t["frames"]:
                    arr = np.array(t["frames"][fidx], dtype=np.int32)
                    cv2.polylines(vis, [arr], False, (0, 220, 255), 3)
                    cv2.putText(vis, f"L{t['id']}", tuple(arr[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 220, 255), 2)
            for t in box_tracks:
                if fidx in t["frames"]:
                    b, a = t["frames"][fidx]
                    x1, y1, x2, y2 = [int(round(v)) for v in b]
                    col = (0, 80, 255) if t["label"] == "traffic_light" else (255, 120, 0)
                    cv2.rectangle(vis, (x1, y1), (x2, y2), col, 2)
                    cv2.putText(vis, f"{t['label']}#{t['id']}:{list(a.values())[0]}", (x1, max(20, y1 - 5)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 2)
            cv2.putText(vis, f"{task_name} f{fidx+1:03d} (RAW TOOL)", (15, 32),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)
            rendered_samples.append(cv2.resize(vis, (640, 360)))

    # Write XML tracks
    if drivable_track_frames:
        tr = ET.SubElement(root, "track", id=str(alloc_id()), label="drivable", source="auto")
        for fidx, pts in sorted(drivable_track_frames.items()):
            ET.SubElement(tr, "polygon", frame=str(fidx), keyframe="1", outside="0", occluded="0",
                          points=fmt_pts(pts), z_order="0")

    for t in lane_tracks:
        tr = ET.SubElement(root, "track", id=str(t["id"]), label="lane", source="auto")
        for fidx, pts in sorted(t["frames"].items()):
            pl = ET.SubElement(tr, "polyline", frame=str(fidx), keyframe="1", outside="0", occluded="0",
                               points=fmt_pts(pts), z_order="0")
            ET.SubElement(pl, "attribute", name="type").text = "dut"
            ET.SubElement(pl, "attribute", name="color").text = t["color"]

    for t in box_tracks:
        tr = ET.SubElement(root, "track", id=str(t["id"]), label=t["label"], source="auto")
        for fidx, (box, attrs) in sorted(t["frames"].items()):
            bx = ET.SubElement(tr, "box", frame=str(fidx), keyframe="1", outside="0", occluded="0",
                               xtl=f"{box[0]:.2f}", ytl=f"{box[1]:.2f}", xbr=f"{box[2]:.2f}", ybr=f"{box[3]:.2f}",
                               z_order="0")
            for k, v in attrs.items():
                ET.SubElement(bx, "attribute", name=k).text = v

    xml_out.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(xml_out, encoding="utf-8", xml_declaration=True)

    # Save horizontal strip of 5 sampled frames
    strip = np.hstack(rendered_samples)
    preview_out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(preview_out), strip)

    return {
        "drivable_tracks": 1 if drivable_track_frames else 0,
        "lane_tracks": len(lane_tracks),
        "box_tracks": len(box_tracks),
    }


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    scratch = Path(r"C:\Users\vud20\.gemini\antigravity\brain\0e62b995-876b-4783-985c-e6031e526083\scratch")
    mdir = scratch / "models"
    yolop = ort.InferenceSession(str(mdir / "yolop-640-640.onnx"), providers=["CPUExecutionProvider"])
    yolo = ort.InferenceSession(str(mdir / "yolov8n.onnx"), providers=["CPUExecutionProvider"])

    clips = [("c01", "teamA_c01_ann3"), ("c02", "teamA_c02_ann3"), ("c03", "teamA_c03"), ("c07", "teamA_c07"), ("c08", "teamA_c08")]
    for cid, tname in clips:
        stats = process_clip(
            root / "frames" / cid,
            tname,
            yolop,
            yolo,
            scratch / "prelabel_raw" / f"{tname}.xml",
            scratch / "prelabel_raw" / f"raw_preview_{cid}.jpg",
        )
        print(f"{tname}: {stats}")


if __name__ == "__main__":
    main()
