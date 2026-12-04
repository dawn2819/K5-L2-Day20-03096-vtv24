"""Append B's QC review of ten c09 tracks and rechecks of changed B labels."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SHEET = ROOT / "qc2_sheet.csv"


def main() -> None:
    with SHEET.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        fields = reader.fieldnames
        rows = list(reader)
    assert fields is not None
    existing = {row["check_id"] for row in rows}

    additions = []
    for track_id in range(10):
        if track_id in {0, 1}:
            label, severity, result, issue = "road_curb", "nhe", "loi", "QCV-23 acceleration exceeds 10 px"
        elif track_id == 2:
            label, severity, result, issue = "drivable", "nhe", "loi", "QCV-23 acceleration exceeds 10 px"
        elif track_id in {3, 9}:
            label = "lane" if track_id == 9 else "traffic_sign"
            severity, result, issue = "nhe", "loi", "QCV-23 acceleration exceeds 10 px"
        else:
            label, severity, result, issue = "traffic_sign", "chinh", "dat", "No track warning"
        additions.append(
            {
                "check_id": f"QC-B-{track_id + 1:02d}",
                "clip_id": "c09",
                "frame_or_track": f"track {track_id}",
                "label_or_item": label,
                "qc_code": "QCV-23" if result == "loi" else "QCV-21..24",
                "severity": severity,
                "result": result,
                "checker": "B (Vũ Văn Đằng)",
                "note": f"v1; checked XML across 20 frames and images f00/f09/f19; {issue}",
            }
        )

    rechecks = (
        ("c05", 0, "drivable (occ=20)", "QCV-24", "chinh", "Polygon still covers vehicles after occluded flag was cleared"),
        ("c06", 0, "drivable (occ=20)", "QCV-24", "chinh", "Polygon still covers vehicles after occluded flag was cleared"),
        ("c05", 3, "lane (dut, trang)", "QC1-04", "chinh", "Original lane misses paint; removed from v1"),
        ("c05", 4, "lane (dut, trang)", "QC1-04", "chinh", "Original lane misses paint; removed from v1"),
        ("c06", 2, "lane (dut, trang)", "QC1-04", "chinh", "Original lane misses paint; removed from v1"),
        ("c06", 3, "lane (dut, trang)", "QC1-04", "chinh", "Original lane misses paint; removed from v1"),
        ("c05", 5, "crosswalk", "QC1-04", "chinh", "Original polygon covers road arrows, not a crosswalk; removed from v1"),
    )
    for index, (clip, track, label, code, severity, issue) in enumerate(rechecks, start=11):
        additions.append(
            {
                "check_id": f"QC-B-{index:02d}",
                "clip_id": clip,
                "frame_or_track": (
                    "track 5 (f08-f17)"
                    if track == 5
                    else f"track {track} (f00-f11)"
                    if clip == "c05" and track in {3, 4}
                    else f"track {track} (f00-f19)"
                ),
                "label_or_item": label,
                "qc_code": code,
                "severity": severity,
                "result": "loi",
                "checker": "B (Vũ Văn Đằng)",
                "note": f"v1 recheck; {issue}",
            }
        )

    with SHEET.open("a", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fields)
        writer.writerows(row for row in additions if row["check_id"] not in existing)


if __name__ == "__main__":
    main()
