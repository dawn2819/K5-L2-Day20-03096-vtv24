"""Summarize qc2_sheet.csv, deduplicate D/E checks, and apply Plan B Task 6 decision rules."""

from __future__ import annotations

import argparse
import csv
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

OVERLAP_CLIPS = {"c01", "c02"}
PRIVATE_CLIPS = {f"c{i:02d}" for i in range(3, 11)}


def strip_accents(text: str) -> str:
    """Return lowercase ASCII-folded text for resilient matching."""
    norm = unicodedata.normalize("NFD", text.strip().lower())
    return "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")


def norm_severity(raw: str) -> str:
    """Normalize Vietnamese or ASCII severity values to nang/chinh/nhe/other."""
    s = strip_accents(raw)
    if s in ("nang", "critical", "major_blocker", "high"):
        return "nang"
    if s in ("chinh", "major", "medium"):
        return "chinh"
    if s in ("nhe", "minor", "low"):
        return "nhe"
    return s or "unknown"


def is_error_result(raw: str) -> bool:
    """Return True if result represents a failed check rather than pass/OK."""
    s = strip_accents(raw)
    return s in ("loi", "fail", "error", "ng", "rework", "hold", "khong_dat", "0", "false")


@dataclass(frozen=True)
class DedupeStats:
    """Summary counts after deduplicating checker rows on private clips."""

    total_rows: int
    by_checker: dict[str, int]
    duplicate_count: int
    unique_private_labels: int
    qcd_rows: int
    overlap_rows: int
    err_nang: int
    err_chinh: int
    err_nhe: int
    qcd_counts: dict[str, int]
    error_check_ids: list[str]

    @property
    def major_rate_pct(self) -> float:
        if self.unique_private_labels == 0:
            return 0.0
        return 100.0 * self.err_chinh / self.unique_private_labels


def load_csv_rows(path: Path) -> list[dict[str, str]]:
    """Load UTF-8 CSV rows, returning empty list if missing or header-only."""
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return [dict(r) for r in csv.DictReader(f)]


def analyze_qc2(rows: list[dict[str, str]]) -> DedupeStats:
    """Deduplicate qc2_sheet rows by (clip_id, frame_or_track, label_or_item)."""
    by_checker: dict[str, int] = {}
    qcd_counts = {"QCD-25": 0, "QCD-26": 0, "QCD-27": 0}
    seen_private_keys: dict[tuple[str, str, str], dict[str, str]] = {}
    qcd_rows = 0
    overlap_rows = 0
    duplicate_count = 0

    err_nang = 0
    err_chinh = 0
    err_nhe = 0
    error_check_ids: list[str] = []

    for row in rows:
        cid = strip_accents(row.get("clip_id", ""))
        frame_or_track = strip_accents(row.get("frame_or_track", ""))
        label_or_item = strip_accents(row.get("label_or_item", ""))
        qc_code = row.get("qc_code", "").strip().upper()
        checker = row.get("checker", "").strip() or "?"
        sev = norm_severity(row.get("severity", ""))
        failed = is_error_result(row.get("result", ""))

        by_checker[checker] = by_checker.get(checker, 0) + 1

        if qc_code.startswith("QCD-"):
            qcd_rows += 1
            if failed and qc_code in qcd_counts:
                qcd_counts[qc_code] += 1
            if failed:
                if sev == "nang":
                    err_nang += 1
                elif sev == "chinh":
                    err_chinh += 1
                elif sev == "nhe":
                    err_nhe += 1
                if row.get("check_id"):
                    error_check_ids.append(row["check_id"].strip())
            continue

        if cid in OVERLAP_CLIPS:
            overlap_rows += 1
            continue

        key = (cid, frame_or_track, label_or_item)
        if key in seen_private_keys:
            duplicate_count += 1
            prev = seen_private_keys[key]
            # Keep failed status if either checker flagged an error on the same item.
            if failed and not is_error_result(prev.get("result", "")):
                seen_private_keys[key] = row
        else:
            seen_private_keys[key] = row

    for row in seen_private_keys.values():
        if not is_error_result(row.get("result", "")):
            continue
        sev = norm_severity(row.get("severity", ""))
        if sev == "nang":
            err_nang += 1
        elif sev == "chinh":
            err_chinh += 1
        elif sev == "nhe":
            err_nhe += 1
        if row.get("check_id"):
            error_check_ids.append(row["check_id"].strip())

    return DedupeStats(
        total_rows=len(rows),
        by_checker=by_checker,
        duplicate_count=duplicate_count,
        unique_private_labels=len(seen_private_keys),
        qcd_rows=qcd_rows,
        overlap_rows=overlap_rows,
        err_nang=err_nang,
        err_chinh=err_chinh,
        err_nhe=err_nhe,
        qcd_counts=qcd_counts,
        error_check_ids=error_check_ids,
    )


def check_pending_forms(edge_rows: list[dict[str, str]]) -> list[str]:
    """Return case_ids whose form_status requires coach follow-up (Need info/pending)."""
    pending: list[str] = []
    for row in edge_rows:
        st = strip_accents(row.get("form_status", ""))
        if st in ("need_info", "need info", "pending", "cho_duyet", "waiting"):
            cid = row.get("case_id", "").strip()
            cr = row.get("cr_id", "").strip()
            pending.append(f"{cid}({cr})" if cr else cid)
    return pending


def decide(stats: DedupeStats, pending_forms: list[str], missing_qcd25_source: bool) -> tuple[str, list[str]]:
    """Apply Plan B 5-step decision hierarchy in strict order 1 -> 5."""
    reasons: list[str] = []
    if stats.unique_private_labels < 60:
        reasons.append(f"Bước 1: N = {stats.unique_private_labels} < 60 nhãn (cần D/E kiểm thêm)")
        return "CHƯA CHỐT (kiểm thêm để N >= 60)", reasons
    if stats.err_nang > 0:
        if missing_qcd25_source and stats.qcd_counts.get("QCD-25", 0) == stats.err_nang:
            reasons.append(f"Bước 2: Có {stats.err_nang} lỗi nặng QCD-25 thiếu thông tin nguồn")
            return "Hold", reasons
        reasons.append(f"Bước 2: Có {stats.err_nang} lỗi nặng (>= 1)")
        return "Rework", reasons
    if stats.major_rate_pct > 5.0:
        reasons.append(
            f"Bước 3: Tỉ lệ lỗi chính = {stats.err_chinh}/{stats.unique_private_labels} "
            f"= {stats.major_rate_pct:.2f}% (> 5%)"
        )
        return "Rework", reasons
    if pending_forms:
        reasons.append(f"Bước 4: Còn ca chờ coach duyệt: {', '.join(pending_forms)}")
        return "Hold", reasons
    reasons.append(
        f"Bước 5: N={stats.unique_private_labels} (>=60), lỗi nặng=0, "
        f"lỗi chính={stats.major_rate_pct:.2f}% (<=5%), không còn form chờ duyệt"
    )
    return "Release", reasons


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--qc2", type=Path, default=Path("qc2_sheet.csv"))
    ap.add_argument("--edge", type=Path, default=Path("edge_cases.csv"))
    ap.add_argument("--missing-source", action="store_true", help="Flag if QCD-25 failed due to missing source info")
    args = ap.parse_args()

    qc_rows = load_csv_rows(args.qc2)
    edge_rows = load_csv_rows(args.edge)
    stats = analyze_qc2(qc_rows)
    pending = check_pending_forms(edge_rows)
    verdict, reasons = decide(stats, pending, args.missing_source)

    print(f"# Tổng hợp Phiếu QC 2 ({args.qc2.name})")
    print(f"- Tổng dòng: {stats.total_rows} (theo checker: {stats.by_checker})")
    print(f"- Trùng giữa checker (clip riêng): {stats.duplicate_count} -> N = {stats.unique_private_labels} nhãn khác nhau")
    print(f"- Dòng QCD cấp dữ liệu: {stats.qcd_rows} | Dòng overlap (loại khỏi N): {stats.overlap_rows}")
    print(
        f"- Lỗi sau bỏ trùng: nặng={stats.err_nang}, chính={stats.err_chinh} "
        f"({stats.major_rate_pct:.2f}%), nhẹ={stats.err_nhe}"
    )
    print(f"- Lỗi QCD-25..27: {stats.qcd_counts}")
    if stats.error_check_ids:
        print(f"- check_id có lỗi: {', '.join(stats.error_check_ids)}")
    print(f"- Form chờ coach (Need info / pending): {pending or 'Không'}")
    print(f"- Quyết định theo bảng T6: {verdict}")
    for r in reasons:
        print(f"  * {r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
