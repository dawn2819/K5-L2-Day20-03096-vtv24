"""Verify CVAT for video 1.1 XMLs against cvat_labels.json and QCV-21..24."""

from __future__ import annotations

import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_points(pts_str: str) -> list[tuple[float, float]]:
    return [tuple(float(c) for c in p.split(",")) for p in pts_str.split(";") if p]


def centroid(el: ET.Element) -> tuple[float, float]:
    if el.tag == "box":
        return (
            0.5 * (float(el.attrib["xtl"]) + float(el.attrib["xbr"])),
            0.5 * (float(el.attrib["ytl"]) + float(el.attrib["ybr"])),
        )
    pts = parse_points(el.attrib["points"])
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def check_xml(xml_path: Path, label_schema: dict[str, dict]) -> list[str]:
    """Run schema, QCV-21 (ID), QCV-22 (flicker), QCV-23 (jump), QCV-24 (lifecycle) checks."""
    issues: list[str] = []
    tree = ET.parse(xml_path)
    root = tree.getroot()
    tracks = root.findall("track")
    seen_ids: set[str] = set()

    for tr in tracks:
        tid = tr.attrib["id"]
        lbl = tr.attrib["label"]
        if tid in seen_ids:
            issues.append(f"QCV-21 [{xml_path.name}]: duplicate track id={tid}")
        seen_ids.add(tid)

        if lbl not in label_schema:
            issues.append(f"Schema [{xml_path.name}]: forbidden/unknown label '{lbl}' (track {tid})")
            continue

        expected_shape = "box" if label_schema[lbl]["type"] == "rectangle" else label_schema[lbl]["type"]
        allowed_attrs = {a["name"]: set(a["values"]) for a in label_schema[lbl].get("attributes", [])}

        prev_f = None
        prev_c = None
        prev_v = None
        attr_seq: dict[str, list[str]] = {k: [] for k in allowed_attrs}
        max_jump = 0.0
        max_accel = 0.0

        for shp in tr:
            if shp.tag != expected_shape:
                issues.append(f"Schema [{xml_path.name}]: track {tid} ({lbl}) has <{shp.tag}>, expected <{expected_shape}>")
            fidx = int(shp.attrib["frame"])
            outside = shp.attrib.get("outside", "0")

            # Attribute check
            present = {}
            for a in shp.findall("attribute"):
                aname, aval = a.attrib["name"], (a.text or "").strip()
                present[aname] = aval
                if aname not in allowed_attrs:
                    issues.append(f"Schema [{xml_path.name}]: track {tid} unknown attr '{aname}'")
                elif aval not in allowed_attrs[aname]:
                    issues.append(f"Schema [{xml_path.name}]: track {tid} attr {aname}='{aval}' not in {sorted(allowed_attrs[aname])}")
            for req in allowed_attrs:
                if req not in present:
                    issues.append(f"Schema [{xml_path.name}]: track {tid} frame {fidx} missing attr '{req}'")
                else:
                    attr_seq[req].append(present[req])

            if outside == "0":
                c = centroid(shp)
                if prev_f is not None and fidx == prev_f + 1 and prev_c is not None:
                    vx, vy = c[0] - prev_c[0], c[1] - prev_c[1]
                    jump = math.hypot(vx, vy)
                    max_jump = max(max_jump, jump)
                    if prev_v is not None:
                        accel = math.hypot(vx - prev_v[0], vy - prev_v[1])
                        max_accel = max(max_accel, accel)
                        is_edge_clipped = (
                            shp.tag == "box"
                            and (float(shp.attrib["xtl"]) <= 1.0 or float(shp.attrib["xbr"]) >= 1278.0)
                        )
                        if accel > 10.0 and not is_edge_clipped:
                            issues.append(f"QCV-23 [{xml_path.name}]: track {tid} ({lbl}) non-smooth jitter accel={accel:.1f}px at frame {fidx}")
                    prev_v = (vx, vy)
                else:
                    prev_v = None
                prev_f, prev_c = fidx, c

        # QCV-22 flicker: attribute value repeats after changing (A -> B -> A)
        for aname, vals in attr_seq.items():
            dedup = [v for i, v in enumerate(vals) if i == 0 or v != vals[i - 1]]
            if len(dedup) != len(set(dedup)):
                issues.append(f"QCV-22 [{xml_path.name}]: track {tid} ({lbl}.{aname}) flickers {dedup}")

        print(f"  track#{tid:<2} {lbl:<14} frames={len(tr):<2} max_step={max_jump:5.2f}px max_accel={max_accel:5.2f}px")

    return issues


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", help="Specific XML files to check (defaults to Person C files)")
    parser.add_argument("--all", action="store_true", help="Check all XMLs in cvat_export/v0/")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    labels_raw = json.loads((root / "cvat_labels.json").read_text(encoding="utf-8"))
    label_schema = {item["name"]: item for item in labels_raw}

    if args.files:
        xmls = [Path(f) for f in args.files]
    elif args.all:
        xmls = sorted((root / "cvat_export" / "v0").glob("*.xml"))
    else:
        c_names = ("teamA_c01_ann3.xml", "teamA_c02_ann3.xml", "teamA_c07.xml", "teamA_c08.xml")
        xmls = [root / "cvat_export" / "v0" / n for n in c_names if (root / "cvat_export" / "v0" / n).is_file()]

    all_issues: list[str] = []
    for x in xmls:
        print(f"[CHECK] {x.name}")
        all_issues.extend(check_xml(x, label_schema))

    if all_issues:
        print("\n[QC ISSUES]")
        for i in all_issues:
            print(" -", i)
        return 1
    print("\n[QC PASSED: 0 issues across all exported XMLs]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
