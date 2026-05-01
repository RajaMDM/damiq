"""
HEPHAESTUS golden record assembler.

Given a cluster (list of ContributingRecord) and a SurvivorshipPolicy, emit
a golden record dict + provenance metadata.

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import hashlib
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from hephaestus.working.survivorship import ContributingRecord, SurvivorshipPolicy  # noqa: E402
from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


@dataclass
class GoldenRecord:
    master_id: str
    domain: str
    canonical: dict[str, Any]
    contributing_records: list[ContributingRecord] = field(default_factory=list)
    match_confidence: float = 1.0

    def to_dict(self) -> dict:
        return {
            "master_id": self.master_id,
            "domain": self.domain,
            "canonical": self.canonical,
            "match_confidence": self.match_confidence,
            "contributing": [
                {
                    "source_system": c.source_system,
                    "source_record_id": c.source_record_id,
                    "received_at": c.received_at,
                }
                for c in self.contributing_records
            ],
        }


def _generate_master_id(domain: str, contributors: list[ContributingRecord]) -> str:
    """Deterministic master_id from sorted source ids — stable across runs."""
    sig = "|".join(
        sorted(f"{c.source_system}:{c.source_record_id}" for c in contributors)
    )
    h = hashlib.sha1(sig.encode("utf-8")).hexdigest()[:12]
    return f"{domain}-MID-{h}"


def assemble_golden_record(
    domain: str,
    cluster: list[ContributingRecord],
    policy: SurvivorshipPolicy,
    canonical_fields: list[str],
    match_confidence: float = 1.0,
) -> GoldenRecord:
    """Apply survivorship across the cluster's contributors for each canonical field."""
    canonical: dict[str, Any] = {}
    for field_name in canonical_fields:
        winner = policy.survive(field_name, cluster)
        if winner is not None:
            canonical[field_name] = winner

    master_id = _generate_master_id(domain, cluster)
    return GoldenRecord(
        master_id=master_id,
        domain=domain,
        canonical=canonical,
        contributing_records=list(cluster),
        match_confidence=match_confidence,
    )


# ---------------------------------------------------------------------------
# Cluster builder — turn match decisions into clusters via union-find
# ---------------------------------------------------------------------------


class _UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[ra] = rb


def build_clusters(num_records: int, match_pairs: list[tuple[int, int]]) -> list[list[int]]:
    """Build clusters via union-find on the match-decision pairs."""
    uf = _UnionFind(num_records)
    for a, b in match_pairs:
        uf.union(a, b)
    groups: dict[int, list[int]] = defaultdict(list)
    for i in range(num_records):
        groups[uf.find(i)].append(i)
    return list(groups.values())
