"""
HEPHAESTUS survivorship — choose the winning value per field across a cluster.

Each field gets a `SurvivorshipPolicy`. The default policies cover the main
patterns (most-recent, longest-non-null, source-priority, mode, custom).

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


# A "contributing record" carries its source system + a timestamp + the payload.
@dataclass
class ContributingRecord:
    source_system: str
    source_record_id: str
    payload: dict[str, Any]
    received_at: Optional[str] = None  # ISO timestamp


SurvivorshipFn = Callable[[str, list[ContributingRecord]], Any]


# ---------------------------------------------------------------------------
# Policy implementations
# ---------------------------------------------------------------------------


def most_recent(field: str, contributors: list[ContributingRecord]) -> Any:
    """Return the value from the contributor with the most recent received_at."""
    candidates = [c for c in contributors if c.payload.get(field) not in (None, "")]
    if not candidates:
        return None
    candidates.sort(key=lambda c: c.received_at or "", reverse=True)
    return candidates[0].payload.get(field)


def longest_non_null(field: str, contributors: list[ContributingRecord]) -> Any:
    """Return the longest non-empty string value across contributors."""
    vals = [c.payload.get(field) for c in contributors if c.payload.get(field) not in (None, "")]
    if not vals:
        return None
    return max(vals, key=lambda v: len(str(v)))


def mode_value(field: str, contributors: list[ContributingRecord]) -> Any:
    """Return the most-frequent non-null value (ties broken by first occurrence)."""
    vals = [c.payload.get(field) for c in contributors if c.payload.get(field) not in (None, "")]
    if not vals:
        return None
    counts = Counter(str(v) for v in vals)
    top, _ = counts.most_common(1)[0]
    # Preserve original casing/type by finding the first match
    for v in vals:
        if str(v) == top:
            return v
    return top


def source_priority(priority_order: list[str]) -> SurvivorshipFn:
    """Return a fn that picks the first non-null value from the priority sources."""
    def _fn(field: str, contributors: list[ContributingRecord]) -> Any:
        by_source: dict[str, list[ContributingRecord]] = {}
        for c in contributors:
            by_source.setdefault(c.source_system, []).append(c)
        for src in priority_order:
            for c in by_source.get(src, []):
                v = c.payload.get(field)
                if v not in (None, ""):
                    return v
        # fallback: any non-null
        for c in contributors:
            v = c.payload.get(field)
            if v not in (None, ""):
                return v
        return None
    return _fn


def first_non_null(field: str, contributors: list[ContributingRecord]) -> Any:
    for c in contributors:
        v = c.payload.get(field)
        if v not in (None, ""):
            return v
    return None


# ---------------------------------------------------------------------------
# Policy registry — field name -> policy fn
# ---------------------------------------------------------------------------


@dataclass
class SurvivorshipPolicy:
    """A composite policy: per-field overrides + a default fallback."""

    field_policies: dict[str, SurvivorshipFn]
    default_policy: SurvivorshipFn = first_non_null

    def survive(self, field: str, contributors: list[ContributingRecord]) -> Any:
        fn = self.field_policies.get(field, self.default_policy)
        return fn(field, contributors)


# ---------------------------------------------------------------------------
# Default policy for the asset domain — illustrative
# ---------------------------------------------------------------------------


def default_asset_policy() -> SurvivorshipPolicy:
    """A reasonable starting policy for Asset golden record assembly."""
    return SurvivorshipPolicy(
        field_policies={
            "asset_tag": source_priority(["helix_cmms", "stratamatter_erp", "brightline_scada"]),
            "name": longest_non_null,
            "description": longest_non_null,
            "manufacturer": mode_value,
            "model_number": mode_value,
            "lifecycle_state": most_recent,
            "purchase_cost": source_priority(["stratamatter_erp", "helix_cmms"]),
            "currency": mode_value,
            "serial_number": first_non_null,
            "asset_class": mode_value,
            "asset_type": longest_non_null,
            "criticality": most_recent,
            "install_date": first_non_null,
        },
        default_policy=longest_non_null,
    )
