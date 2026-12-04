"""Import a CVAT for video 1.1 XML file into a local CVAT task via cvat_sdk."""

from __future__ import annotations

import argparse
import getpass
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from cvat_sdk import make_client


def summarize_xml(xml_path: Path) -> tuple[int, dict[str, int]]:
    """Parse XML and return (track_count, label_counts) for sanity verification."""
    root = ET.parse(xml_path).getroot()
    tracks = root.findall("track")
    counts: dict[str, int] = {}
    for tr in tracks:
        lbl = tr.attrib.get("label", "unknown")
        counts[lbl] = counts.get(lbl, 0) + 1
    return len(tracks), counts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="http://localhost:8080", help="CVAT server URL")
    parser.add_argument("--user", default="2A202603046", help="CVAT username")
    parser.add_argument("--password", default=None, help="CVAT password (or CVAT_PASSWORD env)")
    parser.add_argument(
        "--project-name",
        default="Day 20 - Road/SVM (teamA)",
        help="Target CVAT project name",
    )
    parser.add_argument("--task", default="teamA_c10", help="Target CVAT task name")
    parser.add_argument(
        "--xml",
        default="cvat_export/v0/teamA_c10_ann5.xml",
        help="Path to CVAT 1.1 XML file",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Verify XML structure and target config without connecting to CVAT",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parent.parent
    xml_path = Path(args.xml)
    if not xml_path.is_absolute():
        xml_path = root / xml_path
    if not xml_path.is_file():
        raise FileNotFoundError(f"Missing XML file: {xml_path}")

    n_tracks, label_counts = summarize_xml(xml_path)
    if args.dry_run:
        print(
            f"[DRY-RUN] XML={xml_path.name} | tracks={n_tracks} {label_counts} "
            f"-> project='{args.project_name}', task='{args.task}'"
        )
        return 0

    password = args.password or os.environ.get("CVAT_PASSWORD")
    if not password:
        password = getpass.getpass(f"Mat khau CVAT ({args.user} @ {args.host}): ")

    with make_client(args.host, credentials=(args.user, password)) as client:
        project_ids = {p.id for p in client.projects.list() if p.name == args.project_name}
        matches = [
            t
            for t in client.tasks.list()
            if t.name == args.task and (not project_ids or t.project_id in project_ids)
        ]
        if not matches:
            raise RuntimeError(
                f"Task '{args.task}' not found in project '{args.project_name}' on {args.host}"
            )
        task = matches[0]
        print(
            f"[IMPORT] Uploading {xml_path.name} ({n_tracks} tracks: {label_counts}) "
            f"to Task #{task.id} ({task.name})..."
        )
        task.import_annotations("CVAT 1.1", str(xml_path))
        jobs = task.get_jobs()
        for j in jobs:
            print(f"[DONE] Open Job: {args.host.rstrip('/')}/tasks/{task.id}/jobs/{j.id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
