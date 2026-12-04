"""Apply reviewer D's verified track edits to B's CVAT video 1.1 exports."""

from __future__ import annotations

import copy
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CLIPS = ("c01", "c02", "c05", "c06")


def main() -> None:
    output_dir = ROOT / "cvat_export" / "v1"
    output_dir.mkdir(parents=True, exist_ok=True)

    for clip in CLIPS:
        source = ROOT / "cvat_export" / "v0" / f"teamA_{clip}_ann2.xml"
        target = output_dir / f"vtv24_{clip}_ann2.xml"
        tree = ET.parse(source)
        root = tree.getroot()
        task_name = root.find("./meta/task/name")
        if task_name is not None:
            task_name.text = f"vtv24_{clip}_ann2"

        tracks = root.findall("track")
        for track in tracks:
            if track.get("label") == "drivable":
                for shape in track:
                    shape.set("occluded", "0")

        if clip == "c01":
            lane = next(track for track in tracks if track.get("id") == "2")
            for shape in lane:
                lane_type = shape.find("./attribute[@name='type']")
                if lane_type is not None:
                    lane_type.text = "lien"

            curb = next(track for track in tracks if track.get("id") == "1")
            edge_lane = copy.deepcopy(curb)
            edge_lane.set("id", str(max(int(track.get("id")) for track in tracks) + 1))
            edge_lane.set("label", "lane")
            for shape in edge_lane:
                points = []
                for point in shape.get("points", "").split(";"):
                    x, y = map(float, point.split(","))
                    points.append(f"{x:.2f},{y + 5:.2f}")
                shape.set("points", ";".join(points))
                ET.SubElement(shape, "attribute", name="type").text = "lien"
                ET.SubElement(shape, "attribute", name="color").text = "trang"
            root.append(edge_lane)

        if clip in {"c05", "c06"}:
            # Review against frames 001, 005, 010, 015, 020 found that the
            # original polylines pass through asphalt without visible paint.
            # Keep the v0 export for comparison and remove unsupported tracks.
            for track in tracks:
                if track.get("label") == "lane":
                    root.remove(track)
                if clip == "c05" and track.get("label") == "crosswalk":
                    root.remove(track)

        ET.indent(tree, space="  ")
        tree.write(target, encoding="utf-8", xml_declaration=True)
        print(target.relative_to(ROOT))


if __name__ == "__main__":
    main()
