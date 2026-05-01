"""
HEPHAESTUS end-to-end mastering pipeline.

Wires:
    blocking → matching → clustering → survivorship → golden record assembly

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from hephaestus.working.blocking import block_assets  # noqa: E402
from hephaestus.working.golden_record import (  # noqa: E402
    GoldenRecord,
    assemble_golden_record,
    build_clusters,
)
from hephaestus.working.matcher import MatchDecision, MlMatcher  # noqa: E402
from hephaestus.working.survivorship import (  # noqa: E402
    ContributingRecord,
    SurvivorshipPolicy,
    default_asset_policy,
)
from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


@dataclass
class MasteringResult:
    domain: str
    input_record_count: int
    candidate_pair_count: int
    auto_match_count: int
    review_count: int
    auto_non_match_count: int
    cluster_count: int
    golden_records: list[GoldenRecord] = field(default_factory=list)
    review_queue: list[MatchDecision] = field(default_factory=list)


class MasteringPipeline:
    """
    One-shot mastering pipeline. Stateless across runs.

    Args:
        domain: Domain name (only 'asset' has a pre-wired blocker today).
        policy: Survivorship policy. Defaults to `default_asset_policy()`.
        match_threshold / non_match_threshold: matcher decision regions.
    """

    DOMAIN_DEFAULTS = {
        "asset": {
            "policy_factory": default_asset_policy,
            "blocker": block_assets,
            "canonical_fields": [
                "asset_tag", "serial_number", "name", "description",
                "asset_class", "asset_type", "manufacturer", "model_number",
                "parent_asset_id", "location_id", "custodian_employee_id",
                "lifecycle_state", "install_date", "decommission_date",
                "purchase_cost", "currency", "criticality",
            ],
        },
    }

    def __init__(
        self,
        domain: str,
        policy: Optional[SurvivorshipPolicy] = None,
        match_threshold: float = 0.75,
        non_match_threshold: float = 0.30,
    ) -> None:
        if domain not in self.DOMAIN_DEFAULTS:
            raise ValueError(
                f"domain '{domain}' not pre-wired. Known: {list(self.DOMAIN_DEFAULTS)}"
            )
        cfg = self.DOMAIN_DEFAULTS[domain]
        self.domain = domain
        self.blocker_fn = cfg["blocker"]
        self.canonical_fields = cfg["canonical_fields"]
        self.policy = policy or cfg["policy_factory"]()
        self.matcher = MlMatcher(
            match_threshold=match_threshold,
            non_match_threshold=non_match_threshold,
        )

    def run(
        self,
        records: list[dict[str, Any]],
        sources: Optional[list[str]] = None,
        record_ids: Optional[list[str]] = None,
    ) -> MasteringResult:
        """
        Execute mastering on canonical-shaped records.

        Args:
            records: list of canonical-shaped dicts (e.g. output of HERMES).
            sources: parallel list of source system names per record.
            record_ids: parallel list of source record ids per record.

        Returns:
            MasteringResult with golden records and review queue.
        """
        n = len(records)
        sources = sources or [r.get("_source_system", "unknown") for r in records]
        record_ids = record_ids or [r.get("_source_record_id", str(i)) for i, r in enumerate(records)]
        if not (len(sources) == n and len(record_ids) == n):
            raise ValueError("sources/record_ids must align with records")

        # 1) Blocking
        candidate_pairs = self.blocker_fn(records)
        # 2) Matching
        decisions = self.matcher.predict(records, candidate_pairs)
        # 3) Clustering on match decisions only
        match_pairs = [(d.a_index, d.b_index) for d in decisions if d.decision == "match"]
        clusters = build_clusters(num_records=n, match_pairs=match_pairs)
        # 4) Survivorship + golden record assembly
        now = datetime.utcnow().isoformat()
        contributors_for_index: list[ContributingRecord] = [
            ContributingRecord(
                source_system=sources[i],
                source_record_id=record_ids[i],
                payload=records[i],
                received_at=now,
            )
            for i in range(n)
        ]
        # Average match confidence per cluster
        from collections import defaultdict
        cluster_pair_probs: dict[int, list[float]] = defaultdict(list)
        # Map every record idx to its cluster-id
        record_to_cluster: dict[int, int] = {}
        for cid, members in enumerate(clusters):
            for m in members:
                record_to_cluster[m] = cid
        for d in decisions:
            if d.decision == "match":
                cid = record_to_cluster.get(d.a_index)
                if cid is not None:
                    cluster_pair_probs[cid].append(d.probability)

        golden_records: list[GoldenRecord] = []
        for cid, members in enumerate(clusters):
            cluster_contribs = [contributors_for_index[i] for i in members]
            avg_conf = (
                sum(cluster_pair_probs[cid]) / len(cluster_pair_probs[cid])
                if cluster_pair_probs.get(cid) else 1.0
            )
            gr = assemble_golden_record(
                domain=self.domain,
                cluster=cluster_contribs,
                policy=self.policy,
                canonical_fields=self.canonical_fields,
                match_confidence=float(avg_conf),
            )
            golden_records.append(gr)

        # Auto-counts
        auto_match = sum(1 for d in decisions if d.decision == "match")
        review = sum(1 for d in decisions if d.decision == "review")
        auto_non = sum(1 for d in decisions if d.decision == "non_match")

        result = MasteringResult(
            domain=self.domain,
            input_record_count=n,
            candidate_pair_count=len(candidate_pairs),
            auto_match_count=auto_match,
            review_count=review,
            auto_non_match_count=auto_non,
            cluster_count=len(clusters),
            golden_records=golden_records,
            review_queue=[d for d in decisions if d.decision == "review"],
        )
        logger.info(
            "mastering complete: %d records -> %d clusters / %d golden records (review=%d)",
            n, len(clusters), len(golden_records), review,
        )
        return result


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(description="HEPHAESTUS mastering pipeline")
    p.add_argument("--domain", default="asset")
    p.add_argument("--output", default=None)
    args = p.parse_args(argv)

    sys.path.insert(0, str(_REPO_ROOT))
    from hermes.working.ingestion_pipeline import run_asset_demo  # noqa: E402

    canonical_records = run_asset_demo()
    records = [r.canonical for r in canonical_records]
    sources = [r.source_system for r in canonical_records]
    record_ids = [r.source_record_id for r in canonical_records]

    pipeline = MasteringPipeline(domain=args.domain)
    result = pipeline.run(records, sources=sources, record_ids=record_ids)

    payload = {
        "summary": {
            "input_records": result.input_record_count,
            "candidate_pairs": result.candidate_pair_count,
            "auto_match": result.auto_match_count,
            "auto_non_match": result.auto_non_match_count,
            "review": result.review_count,
            "cluster_count": result.cluster_count,
        },
        "golden_records": [g.to_dict() for g in result.golden_records],
        "review_queue": [
            {
                "a": result.golden_records and records[d.a_index].get("name", ""),
                "b": result.golden_records and records[d.b_index].get("name", ""),
                "probability": d.probability,
            }
            for d in result.review_queue
        ],
    }
    text = json.dumps(payload, indent=2, default=str)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
        logger.info("wrote mastering result to %s", args.output)
    else:
        print(text[:6000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
