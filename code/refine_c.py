"""Refine Person C annotations (c01_ann3, c02_ann3, c07, c08) per guideline_v0.md."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator

# Keyframe coordinates directly verified on 1280x720 gridded frames (0-indexed: 0, 4, 9, 14, 19).
# Note: polygon/polyline keyframe lists for a track share vertex count so CVAT interpolation is 1-to-1.

CLIP_SPECS: dict[str, dict] = {
    "c01": {
        "task_name": "teamA_c01_ann3",
        "tracks": [
            {
                "label": "drivable",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    # 10-point polygon framing the drivable carriageway cleanly around foreground vehicles
                    0: [(220, 719), (265, 650), (325, 598), (332, 650), (595, 652), (618, 560), (775, 558), (975, 650), (1120, 719), (600, 719)],
                    4: [(245, 719), (285, 645), (365, 595), (370, 648), (612, 648), (620, 558), (785, 558), (985, 655), (1085, 719), (600, 719)],
                    9: [(235, 719), (305, 640), (410, 590), (415, 640), (612, 638), (622, 556), (795, 556), (900, 645), (900, 719), (580, 719)],
                    14: [(210, 719), (295, 640), (455, 588), (460, 622), (622, 620), (630, 554), (795, 554), (805, 635), (812, 719), (530, 719)],
                    19: [(210, 719), (315, 632), (495, 578), (498, 608), (635, 606), (642, 552), (748, 552), (758, 642), (835, 719), (530, 719)],
                },
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "trang"},
                "keyframes": {
                    0: [(738, 540), (808, 598), (878, 658), (948, 719)],
                    4: [(734, 536), (802, 595), (872, 656), (942, 719)],
                    9: [(728, 535), (792, 595), (855, 655), (918, 715)],
                    14: [(722, 534), (778, 594), (832, 656), (886, 719)],
                    19: [(716, 534), (766, 594), (816, 656), (866, 719)],
                },
                "occluded_frames": set(range(10, 20)),  # Partially occluded by right champagne sedan entering frame
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(170, 686), (242, 638), (312, 594), (378, 558)],
                    4: [(160, 688), (236, 638), (310, 594), (380, 558)],
                    9: [(145, 690), (225, 640), (305, 594), (382, 556)],
                    14: [(125, 692), (212, 640), (300, 592), (386, 554)],
                    19: [(105, 692), (200, 636), (294, 588), (388, 552)],
                },
                "occluded_frames": set(range(0, 14)),  # Left scooter overlaps median curb in f001..f014
            },
            {
                "label": "traffic_light",
                "shape": "rectangle",
                "attrs": {"color": "xanh"},
                "keyframes": {
                    0: (882, 358, 900, 405),
                    4: (890, 356, 909, 404),
                    9: (901, 346, 922, 398),
                    14: (926, 334, 949, 390),
                    19: (961, 320, 987, 381),
                },
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "cam"},
                "keyframes": {
                    9: (534, 415, 550, 428),
                    14: (532, 411, 549, 427),
                    19: (528, 405, 548, 425),
                },
                "occluded_frames": {9, 10, 11},  # Partially behind Kia roof at f010..f012
            },
        ],
    },
    "c02": {
        "task_name": "teamA_c02_ann3",
        "tracks": [
            {
                "label": "drivable",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    0: [(110, 719), (120, 610), (310, 560), (535, 515), (725, 515), (845, 558), (1055, 622), (1250, 719)],
                    4: [(40, 719), (115, 608), (315, 558), (540, 515), (725, 515), (845, 558), (1060, 626), (1255, 719)],
                    9: [(20, 719), (115, 605), (320, 556), (545, 514), (720, 514), (840, 556), (1055, 632), (1255, 719)],
                    14: [(20, 719), (110, 608), (325, 555), (545, 514), (710, 514), (820, 555), (1040, 634), (1245, 719)],
                    19: [(20, 719), (110, 610), (325, 556), (545, 515), (705, 515), (815, 558), (1025, 638), (1230, 719)],
                },
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "trang"},
                "keyframes": {
                    0: [(605, 520), (578, 568), (542, 628), (500, 700)],
                    4: [(602, 520), (574, 568), (538, 628), (496, 700)],
                    9: [(598, 520), (570, 568), (534, 628), (492, 700)],
                    14: [(596, 520), (568, 568), (530, 628), (488, 700)],
                    19: [(594, 520), (565, 568), (528, 628), (485, 700)],
                },
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(105, 605), (275, 565), (415, 535), (525, 515)],
                    4: [(55, 616), (240, 572), (395, 538), (520, 515)],
                    9: [(30, 620), (225, 574), (385, 538), (515, 515)],
                    14: [(25, 620), (220, 574), (380, 538), (510, 515)],
                    19: [(20, 625), (215, 576), (375, 540), (505, 515)],
                },
                "occluded_frames": {0, 1, 13, 14, 15, 16, 17, 18, 19},
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(735, 522), (860, 555), (1055, 615), (1260, 695)],
                    4: [(730, 522), (860, 556), (1060, 620), (1265, 702)],
                    9: [(725, 520), (850, 556), (1055, 626), (1265, 710)],
                    14: [(715, 520), (835, 555), (1045, 632), (1255, 716)],
                    19: [(710, 520), (825, 558), (1035, 636), (1245, 718)],
                },
                "occluded_frames": {0, 1, 2, 3, 4, 5, 6, 16, 17, 18, 19},
            },
        ],
    },
    "c07": {
        "task_name": "teamA_c07",
        "tracks": [
            {
                "label": "drivable",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    0: [(145, 719), (175, 560), (350, 520), (550, 520), (740, 520), (920, 585), (1120, 668), (1240, 719)],
                    4: [(210, 719), (255, 562), (380, 520), (555, 520), (745, 520), (925, 588), (1135, 674), (1250, 719)],
                    9: [(210, 719), (285, 565), (400, 520), (565, 520), (750, 520), (935, 592), (1150, 682), (1255, 719)],
                    14: [(185, 719), (305, 565), (415, 520), (570, 520), (755, 520), (945, 596), (1080, 680), (1120, 719)],
                    19: [(155, 719), (315, 565), (420, 520), (575, 520), (760, 520), (955, 600), (1155, 688), (1250, 719)],
                },
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "trang"},
                "keyframes": {
                    0: [(522, 565), (500, 610), (475, 662), (450, 719)],
                    4: [(518, 565), (492, 612), (464, 665), (434, 719)],
                    9: [(512, 565), (484, 612), (454, 665), (422, 719)],
                    14: [(510, 565), (482, 612), (452, 665), (420, 719)],
                    19: [(508, 565), (480, 612), (450, 665), (418, 719)],
                },
                "occluded_frames": {5, 6, 7, 8},
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(160, 540), (225, 525), (295, 512)],
                    4: [(180, 535), (242, 522), (308, 510)],
                    5: [(185, 534), (246, 521), (310, 510)],
                },
                "occluded_frames": {4, 5},
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(740, 516), (885, 568), (1055, 635), (1235, 718)],
                    4: [(748, 514), (892, 568), (1065, 638), (1245, 718)],
                    9: [(755, 512), (900, 566), (1080, 642), (1252, 718)],
                    14: [(760, 510), (908, 566), (1095, 648), (1255, 718)],
                    19: [(765, 508), (915, 565), (1115, 654), (1258, 718)],
                },
                "occluded_frames": {9, 10, 11, 14, 15},
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "chi_dan"},
                "keyframes": {
                    0: (785, 353, 818, 392),
                    4: (830, 324, 875, 380),
                    6: (858, 307, 910, 370),
                    9: (925, 270, 990, 345),
                    11: (990, 232, 1070, 315),
                    13: (1082, 180, 1180, 276),
                    14: (1138, 148, 1245, 248),
                    15: (1212, 108, 1279, 210),
                },
                "end_outside": 16,
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "nguy_hiem"},
                "keyframes": {
                    0: (702, 408, 720, 426),
                    4: (721, 402, 740, 422),
                    9: (743, 396, 766, 420),
                    14: (771, 386, 797, 414),
                    19: (818, 362, 853, 398),
                },
                "occluded_frames": {0, 1, 2},
            },
        ],
    },
    "c08": {
        "task_name": "teamA_c08",
        "tracks": [
            {
                "label": "drivable",
                "shape": "polygon",
                "attrs": {},
                "keyframes": {
                    0: [(110, 719), (265, 595), (435, 535), (550, 505), (695, 505), (845, 550), (1045, 622), (1260, 719)],
                    4: [(95, 719), (165, 595), (345, 545), (540, 505), (695, 505), (845, 550), (1045, 624), (1260, 719)],
                    9: [(95, 719), (145, 592), (345, 542), (540, 505), (705, 505), (855, 554), (1060, 630), (1265, 719)],
                    12: [(145, 719), (245, 590), (395, 536), (546, 505), (708, 505), (860, 558), (1075, 640), (1260, 719)],
                    14: [(180, 719), (320, 588), (425, 532), (550, 505), (710, 505), (865, 560), (1085, 646), (1255, 719)],
                    19: [(140, 719), (275, 585), (415, 530), (545, 505), (715, 505), (885, 568), (1115, 662), (1250, 719)],
                },
            },
            {
                "label": "lane",
                "shape": "polyline",
                "attrs": {"type": "dut", "color": "vang"},
                "keyframes": {
                    0: [(565, 522), (550, 562), (532, 608), (512, 662)],
                    4: [(562, 522), (546, 562), (528, 608), (508, 662)],
                    9: [(558, 522), (542, 562), (524, 608), (504, 662)],
                    14: [(556, 522), (540, 562), (522, 608), (502, 662)],
                    19: [(554, 522), (538, 562), (520, 608), (500, 662)],
                },
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(0, 632), (185, 586), (375, 540), (535, 505)],
                    4: [(0, 628), (185, 584), (375, 538), (535, 505)],
                    9: [(0, 628), (185, 584), (375, 538), (535, 505)],
                    14: [(0, 626), (175, 584), (370, 538), (535, 505)],
                    19: [(0, 624), (170, 584), (365, 540), (535, 505)],
                },
                "occluded_frames": {0, 1, 2, 3, 4, 12, 13, 14, 15, 16, 17, 18, 19},
            },
            {
                "label": "road_curb",
                "shape": "polyline",
                "attrs": {},
                "keyframes": {
                    0: [(755, 508), (945, 565), (1145, 638), (1278, 695)],
                    4: [(745, 508), (915, 562), (1105, 634), (1278, 704)],
                    9: [(725, 508), (855, 554), (1055, 628), (1262, 718)],
                    14: [(728, 510), (872, 560), (1085, 646), (1256, 718)],
                    19: [(735, 512), (890, 570), (1115, 662), (1250, 718)],
                },
                "occluded_frames": {0, 1, 2, 3, 4, 5, 6},
            },
            {
                "label": "traffic_sign",
                "shape": "rectangle",
                "attrs": {"group": "cam"},
                "keyframes": {
                    0: (670, 449, 681, 463),
                    4: (665, 448, 677, 462),
                    9: (660, 445, 674, 460),
                    14: (663, 442, 678, 459),
                    19: (671, 434, 687, 453),
                },
            },
        ],
    },
}


def interp_seq(kf_dict: dict[int, list | tuple], is_box: bool) -> list[tuple[int, int, list | tuple]]:
    """Interpolate keyframes smoothly (PCHIP when >=3 keyframes, linear otherwise)."""
    keys = sorted(kf_dict.keys())
    f_range = np.arange(keys[0], keys[-1] + 1)

    if is_box:
        arr = np.array([kf_dict[k] for k in keys], dtype=float)  # (K, 4)
        if len(keys) >= 3:
            interp_vals = np.column_stack([PchipInterpolator(keys, arr[:, i])(f_range) for i in range(4)])
        else:
            interp_vals = np.column_stack([np.interp(f_range, keys, arr[:, i]) for i in range(4)])
        interp_vals[:, [0, 2]] = np.clip(interp_vals[:, [0, 2]], 0.0, 1279.0)
        interp_vals[:, [1, 3]] = np.clip(interp_vals[:, [1, 3]], 0.0, 719.0)
        return [
            (int(f), 1 if int(f) in kf_dict else 0, tuple(float(v) for v in row))
            for f, row in zip(f_range, interp_vals)
        ]

    n_pts = len(kf_dict[keys[0]])
    arr = np.array([kf_dict[k] for k in keys], dtype=float)  # (K, n_pts, 2)
    out_arr = np.zeros((len(f_range), n_pts, 2), dtype=float)
    for p_idx in range(n_pts):
        for c_idx in range(2):
            if len(keys) >= 3:
                out_arr[:, p_idx, c_idx] = PchipInterpolator(keys, arr[:, p_idx, c_idx])(f_range)
            else:
                out_arr[:, p_idx, c_idx] = np.interp(f_range, keys, arr[:, p_idx, c_idx])
    out_arr[:, :, 0] = np.clip(out_arr[:, :, 0], 0.0, 1279.0)
    out_arr[:, :, 1] = np.clip(out_arr[:, :, 1], 0.0, 719.0)
    return [
        (int(f), 1 if int(f) in kf_dict else 0, [(float(pt[0]), float(pt[1])) for pt in pts])
        for f, pts in zip(f_range, out_arr)
    ]


def fmt_pts(pts: list[tuple[float, float]]) -> str:
    return ";".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def write_clip_xml(root_dir: Path, cid: str, spec: dict, preview_dir: Path) -> Path:
    """Write refined CVAT for video 1.1 XML and render 5-frame verification strip."""
    task_name = spec["task_name"]
    xml_root = ET.Element("annotations")
    ET.SubElement(xml_root, "version").text = "1.1"
    meta = ET.SubElement(xml_root, "meta")
    task_el = ET.SubElement(meta, "task")
    ET.SubElement(task_el, "name").text = task_name
    ET.SubElement(task_el, "size").text = "20"
    ET.SubElement(task_el, "mode").text = "interpolation"

    # Store per-frame overlay info for verification rendering
    per_frame_draw: dict[int, list] = {i: [] for i in range(20)}

    for tid, tr_spec in enumerate(spec["tracks"]):
        lbl = tr_spec["label"]
        shp = tr_spec["shape"]
        attrs = tr_spec.get("attrs", {})
        occ_set = tr_spec.get("occluded_frames", set())
        seq = interp_seq(tr_spec["keyframes"], is_box=(shp == "rectangle"))
        end_outside = tr_spec.get("end_outside")
        if end_outside is None and seq[-1][0] < 19:
            end_outside = seq[-1][0] + 1

        tr_el = ET.SubElement(xml_root, "track", id=str(tid), label=lbl, source="manual")
        for fidx, is_kf, val in seq:
            occ = "1" if fidx in occ_set else "0"
            if shp == "rectangle":
                el = ET.SubElement(
                    tr_el,
                    "box",
                    frame=str(fidx),
                    keyframe=str(is_kf),
                    outside="0",
                    occluded=occ,
                    xtl=f"{val[0]:.2f}",
                    ytl=f"{val[1]:.2f}",
                    xbr=f"{val[2]:.2f}",
                    ybr=f"{val[3]:.2f}",
                    z_order="0",
                )
            else:
                el = ET.SubElement(
                    tr_el,
                    shp,
                    frame=str(fidx),
                    keyframe=str(is_kf),
                    outside="0",
                    occluded=occ,
                    points=fmt_pts(val),
                    z_order="0",
                )
            for k, v in attrs.items():
                ET.SubElement(el, "attribute", name=k).text = str(v)
            per_frame_draw[fidx].append((tid, lbl, shp, val, attrs, occ))

        if end_outside is not None and end_outside <= 19:
            last_val = seq[-1][2]
            if shp == "rectangle":
                el = ET.SubElement(
                    tr_el,
                    "box",
                    frame=str(end_outside),
                    keyframe="1",
                    outside="1",
                    occluded="0",
                    xtl=f"{last_val[0]:.2f}",
                    ytl=f"{last_val[1]:.2f}",
                    xbr=f"{last_val[2]:.2f}",
                    ybr=f"{last_val[3]:.2f}",
                    z_order="0",
                )
            else:
                el = ET.SubElement(
                    tr_el,
                    shp,
                    frame=str(end_outside),
                    keyframe="1",
                    outside="1",
                    occluded="0",
                    points=fmt_pts(last_val),
                    z_order="0",
                )
            for k, v in attrs.items():
                ET.SubElement(el, "attribute", name=k).text = str(v)

    out_xml = root_dir / "cvat_export" / "v0" / f"{task_name}.xml"
    out_xml.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(xml_root, space="  ")
    ET.ElementTree(xml_root).write(out_xml, encoding="utf-8", xml_declaration=True)

    # Render verification strip at frames 0, 4, 9, 14, 19
    jpgs = sorted((root_dir / "frames" / cid).glob("*.jpg"))
    panels = []
    for fidx in (0, 4, 9, 14, 19):
        img = cv2.imread(str(jpgs[fidx]))
        for tid, lbl, shp, val, attrs, occ in per_frame_draw[fidx]:
            if lbl == "drivable":
                arr = np.array(val, dtype=np.int32)
                ov = img.copy()
                cv2.fillPoly(ov, [arr], (0, 190, 80))
                img = cv2.addWeighted(ov, 0.28, img, 0.72, 0)
                cv2.polylines(img, [arr], True, (0, 255, 110), 2)
            elif lbl == "lane":
                arr = np.array(val, dtype=np.int32)
                col = (0, 220, 255) if attrs.get("color") == "vang" else (255, 255, 0)
                cv2.polylines(img, [arr], False, col, 3)
                cv2.putText(img, f"lane#{tid}", tuple(arr[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 2)
            elif lbl == "road_curb":
                arr = np.array(val, dtype=np.int32)
                col = (0, 140, 255) if occ == "0" else (120, 120, 255)
                cv2.polylines(img, [arr], False, col, 3)
                cv2.putText(img, f"curb#{tid}{'*' if occ=='1' else ''}", tuple(arr[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 2)
            elif shp == "rectangle":
                x1, y1, x2, y2 = [int(round(v)) for v in val]
                col = (0, 255, 0) if lbl == "traffic_light" else (255, 90, 0)
                cv2.rectangle(img, (x1, y1), (x2, y2), col, 2)
                tag = f"{lbl}#{tid}:{list(attrs.values())[0]}{'*' if occ=='1' else ''}"
                cv2.putText(img, tag, (max(5, x1 - 20), max(20, y1 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 2)
        cv2.putText(img, f"{task_name} f{fidx+1:03d} (REFINED)", (15, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 0), 2)
        panels.append(cv2.resize(img, (640, 360)))

    preview_dir.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(preview_dir / f"refined_preview_{cid}.jpg"), np.hstack(panels), [cv2.IMWRITE_JPEG_QUALITY, 90])
    return out_xml


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    preview_dir = Path(r"C:\Users\vud20\.gemini\antigravity\brain\0e62b995-876b-4783-985c-e6031e526083\scratch\refined_preview")
    for cid, spec in CLIP_SPECS.items():
        out = write_clip_xml(root, cid, spec, preview_dir)
        print(f"Wrote {out} ({len(spec['tracks'])} tracks)")


if __name__ == "__main__":
    main()
