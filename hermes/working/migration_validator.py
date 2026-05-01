"""
CHARON migration validator — reconciliation utility.

A migration without reconciliation is a hypothesis, not a delivery. This
module provides three reconciliation primitives every CHARON migration must
run:

    1. count_compare       — row counts per partition
    2. sum_or_hash_compare — numeric column sums OR row hashes
    3. sample_compare      — N random row-by-row field-level comparisons

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import hashlib
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


@dataclass
class ReconciliationResult:
    """Outcome of one reconciliation check."""

    name: str
    passed: bool
    detail: dict[str, Any] = field(default_factory=dict)


def count_compare(source_records: list[dict], target_records: list[dict]) -> ReconciliationResult:
    """Compare row counts. The simplest, cheapest check; never sufficient on its own."""
    s, t = len(source_records), len(target_records)
    return ReconciliationResult(
        name="count_compare",
        passed=(s == t),
        detail={"source_count": s, "target_count": t, "delta": t - s},
    )


def sum_compare(
    source_records: list[dict],
    target_records: list[dict],
    numeric_field: str,
) -> ReconciliationResult:
    """Compare numeric-column sums. Use when there's a meaningful sum-able field."""
    def _sum(rows: Iterable[dict]) -> float:
        total = 0.0
        for r in rows:
            v = r.get(numeric_field)
            if v in (None, ""):
                continue
            try:
                total += float(v)
            except (TypeError, ValueError):
                logger.warning("non-numeric value in %s: %r", numeric_field, v)
        return total

    s, t = _sum(source_records), _sum(target_records)
    # Allow 0.01 tolerance for floating-point noise
    return ReconciliationResult(
        name=f"sum_compare[{numeric_field}]",
        passed=abs(s - t) < 0.01,
        detail={"source_sum": s, "target_sum": t, "delta": t - s},
    )


def hash_compare(
    source_records: list[dict],
    target_records: list[dict],
    key_fields: list[str],
) -> ReconciliationResult:
    """
    Compare hashed-row sets. Each record is hashed by its `key_fields`;
    the source set and target set should match.
    """
    def _hash_set(rows: Iterable[dict]) -> set[str]:
        out = set()
        for r in rows:
            joined = "|".join(str(r.get(k, "")) for k in key_fields)
            out.add(hashlib.sha256(joined.encode("utf-8")).hexdigest())
        return out

    s, t = _hash_set(source_records), _hash_set(target_records)
    only_in_source = s - t
    only_in_target = t - s
    return ReconciliationResult(
        name=f"hash_compare[{','.join(key_fields)}]",
        passed=(not only_in_source and not only_in_target),
        detail={
            "only_in_source": len(only_in_source),
            "only_in_target": len(only_in_target),
        },
    )


def sample_compare(
    source_records: list[dict],
    target_records: list[dict],
    sample_size: int = 50,
    key_field: str = "id",
    compare_fields: list[str] | None = None,
    seed: int = 42,
) -> ReconciliationResult:
    """
    Random sample comparison: pick N source records, find them in target by
    key_field, compare each compare_field. Catches data-loss that count
    and sum checks miss.
    """
    rnd = random.Random(seed)
    target_by_key = {r.get(key_field): r for r in target_records}
    if not source_records:
        return ReconciliationResult(name="sample_compare", passed=False, detail={"error": "no source records"})

    sample = rnd.sample(source_records, min(sample_size, len(source_records)))
    mismatches: list[dict[str, Any]] = []
    for src in sample:
        key = src.get(key_field)
        tgt = target_by_key.get(key)
        if tgt is None:
            mismatches.append({"key": key, "issue": "missing_in_target"})
            continue
        fields = compare_fields or list(src.keys())
        for f in fields:
            if str(src.get(f, "")) != str(tgt.get(f, "")):
                mismatches.append(
                    {
                        "key": key,
                        "field": f,
                        "source_value": src.get(f),
                        "target_value": tgt.get(f),
                    }
                )

    return ReconciliationResult(
        name="sample_compare",
        passed=(not mismatches),
        detail={
            "sample_size": len(sample),
            "mismatch_count": len(mismatches),
            "mismatches": mismatches[:20],  # truncate for readability
        },
    )


def reconcile_all(
    source_records: list[dict],
    target_records: list[dict],
    *,
    numeric_field: str | None = None,
    hash_keys: list[str] | None = None,
    sample_key: str = "id",
) -> dict[str, ReconciliationResult]:
    """
    Run all three reconciliation checks. Returns a dict keyed by check name.
    A migration is 'green' only when every check passes.
    """
    results: dict[str, ReconciliationResult] = {}
    results["count"] = count_compare(source_records, target_records)
    if numeric_field:
        results["sum"] = sum_compare(source_records, target_records, numeric_field)
    if hash_keys:
        results["hash"] = hash_compare(source_records, target_records, hash_keys)
    results["sample"] = sample_compare(source_records, target_records, key_field=sample_key)
    return results
