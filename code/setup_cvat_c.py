"""Set up and export Person C's tasks on local CVAT (http://localhost:8080)."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path

from cvat_sdk import make_client
from cvat_sdk.api_client import exceptions, models
from cvat_sdk.core.proxies.tasks import ResourceType

C_TASK_SPECS = (
    ("c01", "{team}_c01_ann3"),
    ("c02", "{team}_c02_ann3"),
    ("c07", "{team}_c07"),
    ("c08", "{team}_c08"),
)
PRELABEL_CLIP = ("c03", "{team}_c03")


def load_label_models(labels_path: Path) -> list[models.PatchedLabelRequest]:
    """Load Road v2.0 labels JSON and build validated CVAT SDK request objects."""
    raw = json.loads(labels_path.read_text(encoding="utf-8"))
    out: list[models.PatchedLabelRequest] = []
    for item in raw:
        attrs = [
            models.AttributeRequest(
                name=a["name"],
                input_type=models.InputTypeEnum(a["input_type"]),
                mutable=bool(a.get("mutable", False)),
                default_value=str(a["default_value"]),
                values=[str(v) for v in a["values"]],
            )
            for a in item.get("attributes", [])
        ]
        out.append(
            models.PatchedLabelRequest(
                name=item["name"],
                type=item["type"],
                color=item.get("color", "#ff0000"),
                attributes=attrs,
            )
        )
    return out


def collect_task_frames(
    root: Path, team: str, include_c03: bool
) -> list[tuple[str, str, list[Path]]]:
    """Resolve Person C's task names and verify 20 sorted JPG frames per clip."""
    specs = list(C_TASK_SPECS)
    if include_c03:
        specs.append(PRELABEL_CLIP)

    resolved: list[tuple[str, str, list[Path]]] = []
    for cid, template in specs:
        task_name = template.format(team=team)
        clip_dir = root / "frames" / cid
        jpgs = sorted(p for p in clip_dir.glob("*.jpg") if p.is_file())
        if len(jpgs) != 20:
            raise RuntimeError(f"{clip_dir}: expected 20 JPGs, found {len(jpgs)}")
        resolved.append((cid, task_name, jpgs))
    return resolved


def get_or_create_project(client, project_name: str, labels: list[models.PatchedLabelRequest]):
    """Find an existing CVAT project by exact name or create one with Road v2.0 labels."""
    for proj in client.projects.list():
        if proj.name == project_name:
            print(f"[PROJECT] Reusing '{proj.name}' (id={proj.id})")
            return proj
    proj = client.projects.create(
        models.ProjectWriteRequest(name=project_name, labels=labels)
    )
    print(f"[PROJECT] Created '{proj.name}' (id={proj.id})")
    return proj


def find_existing_tasks(client, project_id: int) -> dict[str, object]:
    """Map task names to task objects, preferring the target project_id then any project."""
    all_tasks = client.tasks.list()
    by_name = {t.name: t for t in all_tasks}
    for t in all_tasks:
        if t.project_id == project_id:
            by_name[t.name] = t
    return by_name


def setup_tasks(
    client,
    host_url: str,
    project_id: int,
    tasks_info: list[tuple[str, str, list[Path]]],
) -> None:
    """Create missing CVAT tasks for Person C and upload local frames."""
    existing = find_existing_tasks(client, project_id)
    for cid, task_name, jpgs in tasks_info:
        if task_name in existing:
            task = existing[task_name]
            print(f"[SKIP] Task '{task_name}' already exists (id={task.id})")
        else:
            spec = models.TaskWriteRequest(
                name=task_name,
                project_id=project_id,
                segment_size=20,
            )
            task = client.tasks.create_from_data(
                spec=spec,
                resources=[str(p) for p in jpgs],
                resource_type=ResourceType.LOCAL,
                data_params={
                    "image_quality": 100,
                    "sorting_method": "lexicographical",
                },
            )
            print(f"[CREATED] {cid} -> '{task_name}' (id={task.id}, {len(jpgs)} frames)")

        jobs = task.get_jobs()
        job_urls = [f"{host_url.rstrip('/')}/tasks/{task.id}/jobs/{j.id}" for j in jobs]
        print(f"  Task URL: {host_url.rstrip('/')}/tasks/{task.id}")
        for jurl in job_urls:
            print(f"  Job URL:  {jurl}")


def import_tasks(
    client,
    host_url: str,
    project_id: int,
    tasks_info: list[tuple[str, str, list[Path]]],
    import_dir: Path,
) -> None:
    """Create missing tasks if needed and import CVAT for video 1.1 XML annotations."""
    setup_tasks(client, host_url, project_id, tasks_info)
    existing = find_existing_tasks(client, project_id)
    for _, task_name, _ in tasks_info:
        xml_path = import_dir / f"{task_name}.xml"
        if not xml_path.is_file():
            print(f"[WARN] Missing XML to import: {xml_path}")
            continue
        task = existing[task_name]
        task.import_annotations("CVAT 1.1", str(xml_path))
        jobs = task.get_jobs()
        jurl = f"{host_url.rstrip('/')}/tasks/{task.id}/jobs/{jobs[0].id}" if jobs else f"{host_url.rstrip('/')}/tasks/{task.id}"
        print(f"[IMPORTED] {xml_path.name} -> {jurl}")


def export_tasks(
    client,
    root: Path,
    project_id: int,
    tasks_info: list[tuple[str, str, list[Path]]],
    stage: str,
) -> None:
    """Export Person C's tasks in 'CVAT for video 1.1' XML into cvat_export/<stage>/."""
    out_dir = root / "cvat_export" / stage
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = find_existing_tasks(client, project_id)

    for _, task_name, _ in tasks_info:
        task = existing.get(task_name)
        if not task:
            print(f"[WARN] Task '{task_name}' not found")
            continue
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = Path(tmpdir) / f"{task_name}.zip"
            task.export_dataset(
                format_name="CVAT for video 1.1",
                filename=str(zip_path),
                include_images=False,
            )
            with zipfile.ZipFile(zip_path) as zf:
                xml_candidates = [n for n in zf.namelist() if n.endswith(".xml")]
                if not xml_candidates:
                    raise RuntimeError(f"No XML found in export for {task_name}")
                dest = out_dir / f"{task_name}.xml"
                dest.write_bytes(zf.read(xml_candidates[0]))
                print(f"[EXPORTED] {dest}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="http://localhost:8080", help="Local CVAT base URL")
    parser.add_argument("--project", default=None, help="CVAT project name (defaults to 'Day 20 - Road/SVM (<team>)')")
    parser.add_argument("--team", default="teamA", help="Team prefix (replaces teamX)")
    parser.add_argument("--username", help="Local CVAT username or email")
    parser.add_argument("--labels-json", help="Custom labels JSON path (defaults to cvat_labels.json)")
    parser.add_argument("--include-c03", action="store_true", help="Also create c03 task for T2 pre-label check")
    parser.add_argument("--import-dir", help="Import <task>.xml files from directory (e.g. cvat_export/v0)")
    parser.add_argument("--export", choices=("v0", "v1"), help="Export C's tasks to cvat_export/<stage>/")
    parser.add_argument("--dry-run", action="store_true", help="Validate labels and frame files without connecting")
    return parser.parse_args()


def login_client(client, identifier: str, password: str) -> None:
    """Authenticate against local CVAT using either username or email."""
    if "@" in identifier:
        client.api_client.auth_api.create_login(
            models.LoginSerializerExRequest(email=identifier, password=password)
        )
        if "csrftoken" in client.api_client.cookies:
            client.api_client.configuration.api_key["csrfHeaderAuth"] = (
                client.api_client.cookies["csrftoken"].value
            )
    else:
        client.login((identifier, password))


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parent.parent
    labels_path = Path(args.labels_json) if args.labels_json else root / "cvat_labels.json"
    project_name = args.project or f"Day 20 - Road/SVM ({args.team})"

    label_models = load_label_models(labels_path)
    tasks_info = collect_task_frames(root, args.team, args.include_c03)

    if args.dry_run:
        print(f"[DRY-RUN] Project: {project_name} | Labels ({len(label_models)}): {[l.name for l in label_models]}")
        for cid, task_name, jpgs in tasks_info:
            print(f"  {cid}: {task_name} -> {len(jpgs)} JPGs ({jpgs[0].name} .. {jpgs[-1].name})")
        return 0

    username = args.username or input("CVAT username hoặc email: ").strip()
    password = os.environ.get("CVAT_PASS") or getpass.getpass("CVAT password: ")

    with make_client(args.host) as client:
        try:
            login_client(client, username, password)
        except exceptions.ApiException as exc:
            if exc.status == 400:
                print(
                    "\n[LỖI ĐĂNG NHẬP 400] Sai username/email hoặc mật khẩu trên CVAT local (http://localhost:8080).\n"
                    "- Kiểm tra tên user đang đăng nhập ở góc trên bên phải trang http://localhost:8080.\n"
                    "- Nếu bạn chưa có tài khoản local hoặc quên thông tin đăng nhập, có thể tạo tài khoản mới bằng:\n"
                    "  + Bấm 'Create an account' tại http://localhost:8080, hoặc\n"
                    "  + Chạy: docker exec -it cvat_server bash -ic \"python3 ~/manage.py createsuperuser\"",
                    file=sys.stderr,
                )
                return 1
            raise
        project = get_or_create_project(client, project_name, label_models)
        if args.export:
            export_tasks(client, root, project.id, tasks_info, args.export)
        elif args.import_dir:
            import_tasks(client, args.host, project.id, tasks_info, Path(args.import_dir))
        else:
            setup_tasks(client, args.host, project.id, tasks_info)
    return 0


if __name__ == "__main__":
    sys.exit(main())
