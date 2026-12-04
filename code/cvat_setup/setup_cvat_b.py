"""Set up, inspect, import pre-labels, and export Person B's tasks on local CVAT."""

from __future__ import annotations

import argparse
import getpass
import os
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path

from cvat_sdk import make_client
from cvat_sdk.api_client import exceptions

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from setup_cvat_c import (  # noqa: E402
    find_existing_tasks,
    get_or_create_project,
    load_label_models,
    login_client,
    setup_tasks,
)


@dataclass(frozen=True)
class TaskSpec:
    clip_id: str
    task_template: str
    export_template: str
    alias_templates: tuple[str, ...] = ()
    role_note: str = ""


B_TASK_SPECS: tuple[TaskSpec, ...] = (
    TaskSpec("c01", "{team}_c01_ann2", "{team}_c01_ann2", (), "Overlap 1 - giao lo co den (Hoang Dieu)"),
    TaskSpec("c02", "{team}_c02_ann2", "{team}_c02_ann2", (), "Overlap 2 - hem/vach mo (Chua Lang)"),
    TaskSpec("c05", "{team}_c05", "{team}_c05_ann2", ("{team}_c05_ann2",), "Clip rieng B - vach ro (Huynh Thuc Khang)"),
    TaskSpec("c06", "{team}_c06", "{team}_c06_ann2", ("{team}_c06_ann2",), "Clip rieng B - nhieu bien (Tran Duy Hung)"),
)
C03_SPEC = TaskSpec("c03", "{team}_c03", "{team}_c03_ann2", ("{team}_c03_ann1",), "T2 pre-label check (Hung Vuong)")


def selected_specs(include_c03: bool, clips_filter: list[str] | None, team: str) -> list[TaskSpec]:
    """Return ordered list of TaskSpec matching user flags."""
    specs = list(B_TASK_SPECS)
    wanted = {c.strip().lower() for c in clips_filter} if clips_filter else set()
    if include_c03 or any("c03" in w for w in wanted):
        specs.append(C03_SPEC)
    if not clips_filter:
        return specs
    filtered = [
        s
        for s in specs
        if s.clip_id in wanted
        or s.task_template.format(team=team).lower() in wanted
        or any(w in (s.clip_id, s.task_template.format(team="").lstrip("_").lower()) for w in wanted)
    ]
    if not filtered:
        raise ValueError(f"No matching Person B clips for --clips={clips_filter}")
    return filtered


def collect_frames(root: Path, team: str, specs: list[TaskSpec]) -> list[tuple[TaskSpec, str, list[Path]]]:
    """Validate 20 sorted JPG frames for each requested clip."""
    out: list[tuple[TaskSpec, str, list[Path]]] = []
    for spec in specs:
        task_name = spec.task_template.format(team=team)
        clip_dir = root / "frames" / spec.clip_id
        jpgs = sorted(p for p in clip_dir.glob("*.jpg") if p.is_file())
        if len(jpgs) != 20:
            raise RuntimeError(f"{clip_dir}: expected 20 JPGs, found {len(jpgs)}")
        out.append((spec, task_name, jpgs))
    return out


def resolve_task(existing: dict[str, object], spec: TaskSpec, team: str):
    """Find an existing CVAT task by primary name or known alias."""
    candidates = [spec.task_template.format(team=team)] + [a.format(team=team) for a in spec.alias_templates]
    for name in candidates:
        if name in existing:
            return existing[name]
    return None


def resolve_prelabel_xml(root: Path, team: str, clip_id: str) -> Path | None:
    """Locate cvat_labels.json-compatible pre-label XML for a clip if available."""
    for prefix in (team, "teamA"):
        p = root / "cvat_export" / "prelabel" / f"{prefix}_{clip_id}_prelabel_cvat.xml"
        if p.is_file():
            return p
    return None


def print_status(client, host_url: str, project, team: str, specs: list[TaskSpec]) -> None:
    """Report existing CVAT project labels, task/job status, and annotation counts for B."""
    existing = find_existing_tasks(client, project.id)
    base = host_url.rstrip("/")
    print(f"[PROJECT] #{project.id} '{project.name}' -> {base}/projects/{project.id}")
    try:
        for lbl in project.get_labels():
            if lbl.name in ("lane", "traffic_light", "traffic_sign"):
                attr_info = {a.name: a.values for a in getattr(lbl, "attributes", [])}
                print(f"  [SCHEMA] {lbl.name}: {attr_info}")
    except Exception:
        pass
    for spec in specs:
        task = resolve_task(existing, spec, team)
        expected_name = spec.task_template.format(team=team)
        if task is None:
            print(f"  [MISSING] {spec.clip_id} ({expected_name}) — {spec.role_note}")
            continue
        ann = task.get_annotations()
        n_tracks = len(getattr(ann, "tracks", []) or [])
        n_shapes = len(getattr(ann, "shapes", []) or [])
        jobs = task.get_jobs()
        job_url = f"{base}/tasks/{task.id}/jobs/{jobs[0].id}" if jobs else f"{base}/tasks/{task.id}"
        state = "IN_PROGRESS" if (n_tracks + n_shapes) > 0 else "EMPTY"
        print(
            f"  [{state}] {spec.clip_id}: '{task.name}' (id={task.id}, frames={task.size}, "
            f"tracks={n_tracks}, shapes={n_shapes}) -> {job_url}"
        )


VN_TO_EN_ATTRS: dict[tuple[str, str], dict[str, str]] = {
    ("traffic_light", "color"): {
        "do": "red",
        "vang": "yellow",
        "xanh": "green",
        "tat": "off",
        "khong_ro": "unknown",
    },
    ("lane", "type"): {
        "dut": "dashed",
        "lien": "solid",
    },
    ("lane", "color"): {
        "trang": "white",
        "vang": "yellow",
    },
}


def resolve_dir_xml(
    root: Path, import_dir: Path, spec: TaskSpec, team: str, c03_mode: str
) -> Path | None:
    """Locate XML in import_dir (and cvat_export/prelabel/ fallback for c03)."""
    candidates = [
        import_dir / f"{spec.export_template.format(team=team)}.xml",
        import_dir / f"{spec.task_template.format(team=team)}.xml",
    ]
    if spec.clip_id == "c03":
        if c03_mode == "edited":
            candidates.append(root / "cvat_export" / "prelabel" / f"{team}_c03_edited_b.xml")
            candidates.append(root / "cvat_export" / "prelabel" / "teamA_c03_edited_b.xml")
        elif c03_mode == "prelabel":
            p = resolve_prelabel_xml(root, team, "c03")
            if p:
                candidates.append(p)
    for p in candidates:
        if p.is_file():
            return p
    return None


def adapt_xml_to_project(xml_path: Path, project, tmpdir: Path) -> Path:
    """Adapt attribute values to match live CVAT project labels if server uses road_v2_labels.json."""
    allowed: dict[str, dict[str, set[str]]] = {}
    try:
        for lbl in project.get_labels():
            allowed[lbl.name] = {
                a.name: set(a.values or [])
                for a in (getattr(lbl, "attributes", None) or [])
            }
    except Exception:
        return xml_path

    tree = ET.parse(xml_path)
    root = tree.getroot()
    changed = False
    for tr in root.findall("track"):
        lbl = tr.attrib.get("label", "")
        lbl_attrs = allowed.get(lbl, {})
        for shp in tr:
            for attr in list(shp.findall("attribute")):
                aname = attr.attrib.get("name", "")
                aval = (attr.text or "").strip()
                if aname not in lbl_attrs:
                    continue
                valid_vals = lbl_attrs[aname]
                if aval in valid_vals:
                    continue
                mapped = VN_TO_EN_ATTRS.get((lbl, aname), {}).get(aval)
                if mapped and mapped in valid_vals:
                    attr.text = mapped
                    changed = True

    if not changed:
        return xml_path
    out_path = tmpdir / xml_path.name
    tree.write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


def import_xmls(
    client,
    root: Path,
    host_url: str,
    project,
    team: str,
    resolved: list[tuple[TaskSpec, str, list[Path]]],
    import_dir: Path | None,
    c03_mode: str,
    force: bool,
) -> None:
    """Upload XMLs (from --import-dir or converted pre-labels) to empty tasks without overwriting existing work."""
    existing = find_existing_tasks(client, project.id)
    base = host_url.rstrip("/")
    for spec, task_name, _ in resolved:
        task = resolve_task(existing, spec, team)
        if task is None:
            print(f"[WARN] Task '{task_name}' not found; skipping import")
            continue
        xml_path = (
            resolve_dir_xml(root, import_dir, spec, team, c03_mode)
            if import_dir
            else resolve_prelabel_xml(root, team, spec.clip_id)
        )
        if xml_path is None:
            src_desc = str(import_dir) if import_dir else "cvat_export/prelabel/"
            print(f"[INFO] No XML found for {spec.clip_id} in {src_desc}; skipping")
            continue
        ann = task.get_annotations()
        n_existing = len(getattr(ann, "tracks", []) or []) + len(getattr(ann, "shapes", []) or [])
        if n_existing > 0 and not force:
            print(
                f"[KEEP] '{task.name}' already has {len(ann.tracks)} tracks / {len(ann.shapes)} shapes; "
                f"skipping import (use --force-import to overwrite)"
            )
            continue
        with tempfile.TemporaryDirectory() as td:
            upload_path = adapt_xml_to_project(xml_path, project, Path(td))
            task.import_annotations("CVAT 1.1", str(upload_path))
        jobs = task.get_jobs()
        jurl = f"{base}/tasks/{task.id}/jobs/{jobs[0].id}" if jobs else f"{base}/tasks/{task.id}"
        print(f"[IMPORTED] {xml_path.name} -> '{task.name}' ({jurl})")


def export_b_tasks(
    client,
    root: Path,
    project_id: int,
    team: str,
    specs: list[TaskSpec],
    stage: str,
) -> None:
    """Export Person B's tasks in 'CVAT for video 1.1' XML using ann2 naming convention."""
    out_dir = root / "cvat_export" / stage
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = find_existing_tasks(client, project_id)

    for spec in specs:
        task = resolve_task(existing, spec, team)
        if task is None:
            print(f"[WARN] Task for {spec.clip_id} ('{spec.task_template.format(team=team)}') not found")
            continue
        export_stem = spec.export_template.format(team=team)
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = Path(tmpdir) / f"{export_stem}.zip"
            task.export_dataset(
                format_name="CVAT for video 1.1",
                filename=str(zip_path),
                include_images=False,
            )
            with zipfile.ZipFile(zip_path) as zf:
                xml_candidates = [n for n in zf.namelist() if n.endswith(".xml")]
                if not xml_candidates:
                    raise RuntimeError(f"No XML found in export for {task.name}")
                dest = out_dir / f"{export_stem}.xml"
                dest.write_bytes(zf.read(xml_candidates[0]))
                print(f"[EXPORTED] {task.name} -> {dest}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="http://localhost:8080", help="Local CVAT base URL")
    parser.add_argument("--project", default=None, help="CVAT project name (defaults to 'Day 20 - Road/SVM (<team>)')")
    parser.add_argument("--team", default="teamA", help="Team prefix matching frames/ and cvat_export/")
    parser.add_argument("--username", help="Local CVAT username or email")
    parser.add_argument("--labels-json", help="Custom labels JSON path (defaults to cvat_labels.json)")
    parser.add_argument("--include-c03", action="store_true", help="Include c03 task for T2 pre-label check")
    parser.add_argument("--clips", nargs="+", default=None, help="Optional clip filter (e.g. c03 or c01 c02)")
    parser.add_argument("--status", action="store_true", help="Inspect B's CVAT task/job status and annotation counts")
    parser.add_argument("--import-prelabel", action="store_true", help="Import converted prelabel XMLs into empty tasks")
    parser.add_argument("--import-dir", type=Path, default=None, help="Import refined XMLs from directory (e.g. cvat_export/v0)")
    parser.add_argument(
        "--c03-mode",
        choices=("edited", "prelabel", "none"),
        default="edited",
        help="XML source for c03 when --include-c03 and --import-dir are used",
    )
    parser.add_argument("--force-import", action="store_true", help="Overwrite existing annotations when importing")
    parser.add_argument("--export", choices=("v0", "v1"), help="Export B's tasks into cvat_export/<stage>/")
    parser.add_argument("--dry-run", action="store_true", help="Validate labels, frames, and prelabels without connecting")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parents[2]
    labels_path = Path(args.labels_json) if args.labels_json else root / "cvat_labels.json"
    project_name = args.project or f"Day 20 - Road/SVM ({args.team})"

    specs = selected_specs(include_c03=args.include_c03, clips_filter=args.clips, team=args.team)
    label_models = load_label_models(labels_path)
    resolved = collect_frames(root, args.team, specs)

    if args.dry_run:
        imp_dir = (root / args.import_dir) if (args.import_dir and not args.import_dir.is_absolute()) else args.import_dir
        print(f"[DRY-RUN] Project: {project_name} | Labels ({len(label_models)}): {[l.name for l in label_models]}")
        for spec, task_name, jpgs in resolved:
            if imp_dir is not None:
                xml_src = resolve_dir_xml(root, imp_dir, spec, args.team, args.c03_mode)
                xml_note = f"import={xml_src.relative_to(root) if xml_src else 'NONE'}"
            else:
                pre_xml = resolve_prelabel_xml(root, args.team, spec.clip_id)
                xml_note = f"prelabel={pre_xml.name if pre_xml else 'manual (no prelabel XML)'}"
            export_name = f"{spec.export_template.format(team=args.team)}.xml"
            print(
                f"  {spec.clip_id}: task='{task_name}' -> export='{export_name}' | "
                f"{len(jpgs)} JPGs ({jpgs[0].name}..{jpgs[-1].name}) | {xml_note}"
            )
        return 0

    username = args.username or input("CVAT username hoặc email: ").strip()
    password = os.environ.get("CVAT_PASS") or os.environ.get("CVAT_PASSWORD") or getpass.getpass("CVAT password: ")

    with make_client(args.host) as client:
        try:
            login_client(client, username, password)
        except exceptions.ApiException as exc:
            if exc.status == 400:
                print(
                    "[LỖI ĐĂNG NHẬP 400] Sai username/email hoặc mật khẩu trên CVAT local.",
                    file=sys.stderr,
                )
                return 1
            raise

        project = get_or_create_project(client, project_name, label_models)
        if args.status:
            print_status(client, args.host, project, args.team, specs)
            return 0
        if args.export:
            export_b_tasks(client, root, project.id, args.team, specs, args.export)
            return 0

        existing = find_existing_tasks(client, project.id)
        to_create = [
            (spec.clip_id, spec.task_template.format(team=args.team), jpgs)
            for spec, _, jpgs in resolved
            if resolve_task(existing, spec, args.team) is None
        ]
        if to_create:
            setup_tasks(client, args.host, project.id, to_create)
        else:
            print("[INFO] All selected Person B tasks already exist on CVAT.")

        if args.import_dir or args.import_prelabel:
            imp_dir = (root / args.import_dir) if (args.import_dir and not args.import_dir.is_absolute()) else args.import_dir
            import_xmls(
                client,
                root,
                args.host,
                project,
                args.team,
                resolved,
                import_dir=imp_dir,
                c03_mode=args.c03_mode,
                force=args.force_import,
            )
        else:
            print_status(client, args.host, project, args.team, specs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
