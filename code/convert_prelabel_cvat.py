"""Convert Role A pre-label XMLs to cvat_labels.json-compatible CVAT for video 1.1 XML."""

from __future__ import annotations

import argparse
import copy
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ATTR_VALUE_MAP: dict[tuple[str, str], dict[str, str]] = {
    ("traffic_light", "color"): {
        "red": "do",
        "yellow": "vang",
        "green": "xanh",
        "off": "tat",
        "unknown": "khong_ro",
    },
    ("traffic_sign", "group"): {
        "prohibitory": "cam",
        "warning": "nguy_hiem",
        "mandatory": "hieu_lenh",
        "information": "chi_dan",
        "supplementary": "phu",
    },
    ("lane", "type"): {
        "dashed": "dut",
        "solid": "lien",
        "double_solid": "lien",
        "double_dashed": "dut",
        "solid_dashed": "lien",
        "other": "dut",
    },
    ("lane", "color"): {
        "white": "trang",
        "yellow": "vang",
        "other": "trang",
    },
}


def load_cvat_schema(labels_path: Path) -> dict[str, dict[str, set[str]]]:
    """Build {label_name: {attr_name: allowed_values}} from cvat_labels.json."""
    raw = json.loads(labels_path.read_text(encoding="utf-8"))
    schema: dict[str, dict[str, set[str]]] = {}
    for item in raw:
        schema[item["name"]] = {
            a["name"]: set(str(v) for v in a["values"])
            for a in item.get("attributes", [])
        }
    return schema


def convert_xml(
    src_xml: Path,
    dst_xml: Path,
    schema: dict[str, dict[str, set[str]]],
    task_name: str | None = None,
    other_sign_group: str = "phu",
) -> dict[str, object]:
    """Convert raw pre-label XML to cvat_labels.json schema and sort tracks by integer ID."""
    if other_sign_group not in schema.get("traffic_sign", {}).get("group", set()):
        raise ValueError(f"Invalid --other-sign-group '{other_sign_group}'")

    tree = ET.parse(src_xml)
    src_root = tree.getroot()

    out_root = ET.Element("annotations")
    for child in src_root:
        if child.tag != "track":
            out_root.append(copy.deepcopy(child))

    if task_name:
        name_el = out_root.find("./meta/task/name")
        if name_el is not None:
            name_el.text = task_name

    tracks = sorted(src_root.findall("track"), key=lambda t: int(t.attrib["id"]))
    unmapped_notes: list[str] = []
    dropped_attrs: set[tuple[str, str]] = set()

    for tr in tracks:
        lbl = tr.attrib["label"]
        if lbl not in schema:
            raise ValueError(f"{src_xml.name}: label '{lbl}' not present in cvat_labels.json")

        allowed_attrs = schema[lbl]
        new_tr = ET.SubElement(out_root, "track", dict(tr.attrib))

        for shp in tr:
            new_shp = ET.SubElement(new_tr, shp.tag, dict(shp.attrib))
            for attr in shp.findall("attribute"):
                aname = attr.attrib["name"]
                aval = (attr.text or "").strip()
                if aname not in allowed_attrs:
                    dropped_attrs.add((lbl, aname))
                    continue

                if aval in allowed_attrs[aname]:
                    mapped = aval
                elif (lbl, aname) == ("traffic_sign", "group") and aval == "other":
                    mapped = other_sign_group
                    note = f"track #{tr.attrib['id']} ({lbl}.group: 'other' -> '{mapped}')"
                    if note not in unmapped_notes:
                        unmapped_notes.append(note)
                else:
                    mapped = ATTR_VALUE_MAP.get((lbl, aname), {}).get(aval)
                    if mapped is None or mapped not in allowed_attrs[aname]:
                        raise ValueError(
                            f"{src_xml.name}: track {tr.attrib['id']} {lbl}.{aname}='{aval}' has no valid mapping"
                        )

                new_attr = ET.SubElement(new_shp, "attribute", {"name": aname})
                new_attr.text = mapped

    dst_xml.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(out_root, space="  ")
    ET.ElementTree(out_root).write(dst_xml, encoding="utf-8", xml_declaration=True)
    return {
        "tracks": len(tracks),
        "dropped_attrs": sorted(dropped_attrs),
        "unmapped_notes": unmapped_notes,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", type=Path, required=True, help="Raw pre-label XML path")
    parser.add_argument("--dst", type=Path, required=True, help="Output CVAT-compatible XML path")
    parser.add_argument("--labels-json", type=Path, default=None, help="Path to cvat_labels.json")
    parser.add_argument("--task-name", default=None, help="Override <meta><task><name> in output")
    parser.add_argument(
        "--other-sign-group",
        default="phu",
        help="Fallback cvat_labels.json group value for pre-label traffic_sign group='other'",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parent.parent
    labels_path = args.labels_json or (root / "cvat_labels.json")
    schema = load_cvat_schema(labels_path)
    info = convert_xml(
        src_xml=args.src,
        dst_xml=args.dst,
        schema=schema,
        task_name=args.task_name,
        other_sign_group=args.other_sign_group,
    )
    print(f"[CONVERTED] {args.src.name} -> {args.dst} (tracks={info['tracks']})")
    if info["dropped_attrs"]:
        print(f"  Dropped extra pre-label attrs: {info['dropped_attrs']}")
    for note in info["unmapped_notes"]:
        print(f"  [REVIEW] {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
