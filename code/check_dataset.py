"""Validate Lab Day 20 sources.csv and extracted frames/ against QCD-25 & QCD-27."""

from __future__ import annotations

import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

REQUIRED_SOURCE_COLS = (
    "clip_id",
    "video_file",
    "source_type",
    "url_or_owner",
    "licence_or_consent",
    "recorded_date",
    "location",
    "start_time",
    "scene",
    "conditions",
    "overlap",
)

EXPECTED_CLIPS = [f"c{i:02d}" for i in range(1, 11)]
FRAME_NAME_RE = re.compile(r"^(.+)_(c\d{2})_(\d{3})\.jpg$", re.IGNORECASE)


def normalize_scene(scene_raw: str) -> str:
    """Map free-text scene labels to the 4 required scene buckets."""
    s = scene_raw.strip().lower()
    if "giao lộ" in s or "đèn" in s:
        return "giao lộ có đèn"
    if "vạch rõ" in s:
        return "vạch rõ"
    if "hẻm" in s or "vạch mờ" in s or "không vạch" in s:
        return "hẻm/vạch mờ"
    if "biển" in s:
        return "nhiều biển"
    return s or "chưa gắn"


def check_sources(sources_path: Path) -> tuple[list[dict[str, str]], list[str]]:
    """Validate sources.csv columns, QCD-25 source/license fields, and scene balance."""
    issues: list[str] = []
    if not sources_path.is_file():
        return [], [f"QCD-25: Missing {sources_path}"]

    with sources_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        missing_cols = [c for c in REQUIRED_SOURCE_COLS if c not in fieldnames]
        if missing_cols:
            issues.append(f"QCD-25: sources.csv missing columns: {missing_cols}")
        rows = list(reader)

    if len(rows) != 10:
        issues.append(f"Sources count warning: expected 10 rows, found {len(rows)}")

    base_sources: set[str] = set()
    scene_counts: Counter[str] = Counter()
    overlaps: list[str] = []

    for row in rows:
        cid = row.get("clip_id", "").strip()
        src_type = row.get("source_type", "").strip()
        owner_url = row.get("url_or_owner", "").strip()
        lic = row.get("licence_or_consent", "").strip()
        start_time = row.get("start_time", "").strip()
        scene = row.get("scene", "").strip()

        if not src_type or not owner_url or not lic:
            issues.append(f"QCD-25 [{cid}]: missing source_type/url_or_owner/licence_or_consent")
        if not start_time or not scene:
            issues.append(f"Metadata [{cid}]: missing start_time or scene")

        base_url = owner_url.split("&")[0].split(" ")[0].strip()
        if base_url:
            base_sources.add(base_url)
        scene_counts[normalize_scene(scene)] += 1
        if row.get("overlap", "").strip().lower() in ("yes", "true", "1"):
            overlaps.append(cid)

    if len(base_sources) < 10:
        issues.append(
            f"Lab Rule Warning: only {len(base_sources)} unique source video(s) across {len(rows)} clips "
            f"(guideline expects 10 distinct videos, 1 segment each)."
        )

    for bucket in ("giao lộ có đèn", "vạch rõ", "hẻm/vạch mờ", "nhiều biển"):
        if scene_counts[bucket] < 2:
            issues.append(f"Scene Warning: '{bucket}' has {scene_counts[bucket]} clip(s), need >= 2.")

    if len(overlaps) < 2:
        issues.append(f"Overlap Warning: expected >= 2 overlap clips, found {overlaps}")

    print(f"[sources.csv] rows={len(rows)}, unique_videos={len(base_sources)}, overlaps={overlaps}")
    print(f"[scenes] {dict(scene_counts)}")
    return rows, issues


def check_frames(frames_root: Path) -> list[str]:
    """Validate frame counts, 1280px landscape size, sequence 001..020, and SHA-256 uniqueness."""
    issues: list[str] = []
    seen_hashes: dict[str, str] = {}
    prefixes: set[str] = set()
    total_frames = 0

    for cid in EXPECTED_CLIPS:
        clip_dir = frames_root / cid
        if not clip_dir.is_dir():
            issues.append(f"QCD-27 [{cid}]: missing directory {clip_dir}")
            continue

        jpgs = sorted(p for p in clip_dir.iterdir() if p.is_file() and p.suffix.lower() == ".jpg")
        total_frames += len(jpgs)
        if len(jpgs) != 20:
            issues.append(f"QCD-27 [{cid}]: expected 20 JPGs, found {len(jpgs)}")

        nums: list[int] = []
        dims: set[tuple[int, int]] = set()
        for p in jpgs:
            m = FRAME_NAME_RE.match(p.name)
            if not m or m.group(2).lower() != cid:
                issues.append(f"QCD-27 [{cid}]: unexpected filename '{p.name}'")
            else:
                prefixes.add(m.group(1))
                nums.append(int(m.group(3)))

            with Image.open(p) as im:
                w, h = im.size
                dims.add((w, h))
                if w != 1280 or w <= h:
                    issues.append(f"QCD-27 [{cid}/{p.name}]: invalid size {w}x{h} (need width=1280, landscape)")

            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            rel = f"{cid}/{p.name}"
            if digest in seen_hashes:
                issues.append(f"QCD-27 [{rel}]: duplicate frame content matches {seen_hashes[digest]}")
            seen_hashes[digest] = rel

        expected_nums = list(range(1, 21))
        if nums != expected_nums:
            issues.append(f"QCD-27 [{cid}]: frame indices {nums} != 001..020")

        print(f"  {cid}: {len(jpgs)} JPGs | dims={sorted(dims)} | {jpgs[0].name} .. {jpgs[-1].name}")

    if len(prefixes) > 1:
        issues.append(f"Naming Warning: multiple team prefixes found in frames/: {sorted(prefixes)}")
    elif prefixes:
        print(f"[frames] total={total_frames}, filename_prefix={sorted(prefixes)[0]}, unique_hashes={len(seen_hashes)}")

    return issues


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    _, src_issues = check_sources(root / "sources.csv")
    frm_issues = check_frames(root / "frames")
    all_issues = src_issues + frm_issues

    if all_issues:
        print("\n[ISSUES / WARNINGS FOUND]")
        for item in all_issues:
            print(" -", item)
        return 0
    print("\n[ALL CHECKS PASSED]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
