"""Set up local CVAT project and annotation tasks for Lab Day 20 using cvat_sdk."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import re
import sys
from pathlib import Path

from cvat_sdk import make_client
from cvat_sdk.api_client import models
from cvat_sdk.core.proxies.tasks import ResourceType

ALL_14_SPECS = [
    "c01_ann1",
    "c01_ann2",
    "c01_ann3",
    "c02_ann1",
    "c02_ann2",
    "c02_ann3",
    "c03",
    "c04",
    "c05",
    "c06",
    "c07",
    "c08",
    "c09",
    "c10",
]
CLIP_SPEC_RE = re.compile(r"^(c\d{2})(?:_(ann[1-3]))?$", re.IGNORECASE)


def load_labels(labels_path: Path) -> list[models.PatchedLabelRequest]:
    """Load CVAT label definitions from cvat_labels.json into SDK request objects."""
    raw = json.loads(labels_path.read_text(encoding="utf-8"))
    labels: list[models.PatchedLabelRequest] = []
    for item in raw:
        attrs = [models.AttributeRequest(**a) for a in item.get("attributes", [])]
        labels.append(
            models.PatchedLabelRequest(
                name=item["name"],
                type=item["type"],
                attributes=attrs,
            )
        )
    return labels


def resolve_task_plan(
    specs: list[str], team: str, frames_root: Path
) -> list[tuple[str, list[Path]]]:
    """Resolve clip specs like 'c10' or 'c01_ann2' into (task_name, sorted_frames)."""
    plan: list[tuple[str, list[Path]]] = []
    for spec in specs:
        m = CLIP_SPEC_RE.match(spec.strip())
        if not m:
            raise ValueError(f"Invalid clip spec '{spec}'. Expected e.g. 'c10' or 'c01_ann2'.")
        clip_id = m.group(1).lower()
        suffix = f"_{m.group(2).lower()}" if m.group(2) else ""
        task_name = f"{team}_{clip_id}{suffix}"

        clip_dir = frames_root / clip_id
        if not clip_dir.is_dir():
            raise FileNotFoundError(f"Missing frames directory: {clip_dir}")

        jpgs = sorted(
            p for p in clip_dir.iterdir() if p.is_file() and p.suffix.lower() == ".jpg"
        )
        if len(jpgs) != 20:
            raise ValueError(f"Expected 20 JPG frames in {clip_dir}, found {len(jpgs)}.")
        plan.append((task_name, jpgs))
    return plan


def get_or_create_project(
    client, project_name: str, labels: list[models.PatchedLabelRequest]
):
    """Return existing CVAT project by exact name, or create a new one with labels."""
    for proj in client.projects.list():
        if proj.name == project_name:
            print(f"[Project] Reusing existing project #{proj.id}: {proj.name}")
            return proj
    spec = models.ProjectWriteRequest(name=project_name, labels=labels)
    proj = client.projects.create(spec)
    print(f"[Project] Created project #{proj.id}: {proj.name} ({len(labels)} labels)")
    return proj


def get_or_create_task(client, project_id: int, task_name: str, frames: list[Path]):
    """Return existing task in project by name, or create it and upload 20 frames."""
    for task in client.tasks.list():
        if task.project_id == project_id and task.name == task_name:
            print(f"[Task] Reusing existing task #{task.id}: {task.name}")
            return task

    task_spec = models.TaskWriteRequest(
        name=task_name,
        project_id=project_id,
        segment_size=len(frames),
    )
    data_params = {
        "chunk_size": len(frames),
        "image_quality": 100,
        "sorting_method": "lexicographical",
    }
    task = client.tasks.create_from_data(
        spec=task_spec,
        resources=frames,
        resource_type=ResourceType.LOCAL,
        data_params=data_params,
    )
    print(f"[Task] Created task #{task.id}: {task.name} ({len(frames)} frames)")
    return task


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="http://localhost:8080", help="CVAT server URL")
    parser.add_argument("--user", default="2A202603046", help="CVAT username")
    parser.add_argument("--password", default=None, help="CVAT password (or CVAT_PASSWORD env)")
    parser.add_argument("--team", default="teamA", help="Team prefix (default: teamA)")
    parser.add_argument(
        "--project-name",
        default=None,
        help="CVAT project name (default: 'Day 20 - Road/SVM (<team>)')",
    )
    parser.add_argument(
        "--clips",
        nargs="+",
        default=["c10"],
        help="Clip specs to create tasks for (e.g. c10, c07 c08, or c01_ann2)",
    )
    parser.add_argument(
        "--all-14",
        action="store_true",
        help="Create all 14 standard Day 20 tasks (overrides --clips)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate labels and frame folders without connecting to CVAT",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parent.parent
    project_name = args.project_name or f"Day 20 - Road/SVM ({args.team})"
    specs = ALL_14_SPECS if args.all_14 else args.clips

    labels = load_labels(root / "cvat_labels.json")
    plan = resolve_task_plan(specs, args.team, root / "frames")

    if args.dry_run:
        print(f"[DRY-RUN] Project: {project_name} | Labels: {len(labels)}")
        for task_name, frames in plan:
            print(f"  - {task_name}: {len(frames)} frames ({frames[0].name} .. {frames[-1].name})")
        return 0

    password = args.password or os.environ.get("CVAT_PASSWORD")
    if not password:
        password = getpass.getpass(f"Mat khau CVAT ({args.user} @ {args.host}): ")

    with make_client(args.host, credentials=(args.user, password)) as client:
        project = get_or_create_project(client, project_name, labels)
        print(f"  Project URL: {args.host.rstrip('/')}/projects/{project.id}")
        for task_name, frames in plan:
            task = get_or_create_task(client, project.id, task_name, frames)
            jobs = task.get_jobs()
            job_urls = [
                f"{args.host.rstrip('/')}/tasks/{task.id}/jobs/{j.id}" for j in jobs
            ]
            print(f"  -> {task_name}: {', '.join(job_urls) if job_urls else '(pending)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
