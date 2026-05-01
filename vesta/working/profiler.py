"""
VESTA profiler — column-level statistics on a record set.

Profiling is mandatory before rule definition. Without a profile, rules are
written from imagination, which is how false-positive blocking rules and
false-negative warnings get into production.

Profile output:
    - completeness rate per column
    - cardinality (unique values)
    - top-N values + frequencies
    - inferred type
    - min / max for numeric-looking columns

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


@dataclass
class ColumnProfile:
    name: str
    total: int
    non_null: int
    cardinality: int
    inferred_type: str
    top_values: list[tuple[str, int]] = field(default_factory=list)
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None

    @property
    def completeness(self) -> float:
        return 0.0 if self.total == 0 else self.non_null / self.total


@dataclass
class ProfileReport:
    record_count: int
    columns: list[ColumnProfile] = field(default_factory=list)

    def summary(self) -> str:
        lines = [f"Records: {self.record_count}", ""]
        lines.append(f"{'COLUMN':<28}{'TYPE':<10}{'COMPL%':>8}{'CARD':>8}{'TOP_VALUE':>32}")
        lines.append("-" * 90)
        for c in self.columns:
            top = c.top_values[0][0] if c.top_values else ""
            top_disp = (top[:28] + "...") if len(top) > 30 else top
            lines.append(
                f"{c.name:<28}{c.inferred_type:<10}{c.completeness*100:>7.1f}%{c.cardinality:>8}{top_disp:>32}"
            )
        return "\n".join(lines)


def _infer_type(values: Iterable[str]) -> str:
    """Cheap type inference: int / float / date / bool / str."""
    sample = [v for v in values if v not in (None, "")][:50]
    if not sample:
        return "str"

    def _is_int(v: str) -> bool:
        try:
            int(str(v))
            return True
        except (TypeError, ValueError):
            return False

    def _is_float(v: str) -> bool:
        try:
            float(str(v))
            return True
        except (TypeError, ValueError):
            return False

    def _is_bool(v: str) -> bool:
        return str(v).strip().lower() in ("y", "n", "yes", "no", "true", "false", "0", "1")

    def _is_date(v: str) -> bool:
        s = str(v)
        return any(ch in s for ch in ("-", "/")) and any(ch.isdigit() for ch in s) and len(s) >= 6

    if all(_is_int(v) for v in sample):
        return "int"
    if all(_is_float(v) for v in sample):
        return "float"
    if all(_is_bool(v) for v in sample):
        return "bool"
    if all(_is_date(v) for v in sample):
        return "date"
    return "str"


def profile_records(records: list[dict[str, Any]], top_n: int = 5) -> ProfileReport:
    """
    Build a profile over a list of dict-shaped records.

    Args:
        records: list of dicts (one per record).
        top_n: how many top values to retain per column.

    Returns:
        ProfileReport with per-column statistics.
    """
    if not records:
        return ProfileReport(record_count=0, columns=[])

    columns: list[str] = []
    seen = set()
    for r in records:
        for k in r.keys():
            if k not in seen:
                columns.append(k)
                seen.add(k)

    profiles: list[ColumnProfile] = []
    for col in columns:
        values = [r.get(col) for r in records]
        non_null = [v for v in values if v not in (None, "")]
        counter = Counter(str(v) for v in non_null)
        inferred = _infer_type(values)

        col_profile = ColumnProfile(
            name=col,
            total=len(values),
            non_null=len(non_null),
            cardinality=len(counter),
            inferred_type=inferred,
            top_values=counter.most_common(top_n),
        )

        if inferred in ("int", "float"):
            try:
                numeric = [float(v) for v in non_null]
                if numeric:
                    col_profile.min_value = min(numeric)
                    col_profile.max_value = max(numeric)
            except (TypeError, ValueError):
                pass
        profiles.append(col_profile)

    return ProfileReport(record_count=len(records), columns=profiles)


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(description="VESTA profiler")
    p.add_argument("--source", required=True, help="Path to source CSV")
    p.add_argument("--top-n", type=int, default=5)
    p.add_argument("--json", action="store_true", help="Emit JSON instead of text")
    args = p.parse_args(argv)

    records: list[dict[str, Any]] = []
    with Path(args.source).open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(dict(row))

    report = profile_records(records, top_n=args.top_n)
    if args.json:
        payload = {
            "record_count": report.record_count,
            "columns": [
                {
                    "name": c.name,
                    "total": c.total,
                    "non_null": c.non_null,
                    "completeness": round(c.completeness, 4),
                    "cardinality": c.cardinality,
                    "inferred_type": c.inferred_type,
                    "top_values": c.top_values,
                    "min": c.min_value,
                    "max": c.max_value,
                }
                for c in report.columns
            ],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(report.summary())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
