"""
DAMIQ CLI — single entry point for invoking the Pantheon.

Built on argparse (no external deps). For Click-based version, see comments.

Usage:
    python -m runtimes.cli.damiq run --domain asset --pipeline full
    python -m runtimes.cli.damiq hermes --source <csv> --domain asset
    python -m runtimes.cli.damiq vesta --action profile --source <csv>
    python -m runtimes.cli.damiq vesta --action anomaly --source <csv>
    python -m runtimes.cli.damiq hephaestus --domain asset
    python -m runtimes.cli.damiq sample-data    # generate dirty sample data

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


def _cmd_run(args) -> int:
    """End-to-end: HERMES → VESTA → HEPHAESTUS on a domain."""
    from hermes.working.ingestion_pipeline import run_asset_demo  # noqa: E402
    from hephaestus.working.pipeline import MasteringPipeline  # noqa: E402
    from vesta.working.profiler import profile_records  # noqa: E402

    if args.domain != "asset":
        print(f"Domain '{args.domain}' is not pre-wired. Only 'asset' has a full demo.")
        return 1

    print(f"\n=== HERMES — ingesting {args.domain} sources ===")
    canonical_records = run_asset_demo()
    records = [r.canonical for r in canonical_records]

    print(f"\n=== VESTA — profiling {len(records)} canonical records ===")
    profile = profile_records(records)
    print(profile.summary())

    print(f"\n=== HEPHAESTUS — mastering ===")
    sources = [r.source_system for r in canonical_records]
    record_ids = [r.source_record_id for r in canonical_records]
    pipeline = MasteringPipeline(domain=args.domain)
    result = pipeline.run(records, sources=sources, record_ids=record_ids)
    print(f"\nInput records:        {result.input_record_count}")
    print(f"Candidate pairs:      {result.candidate_pair_count}")
    print(f"Auto-match:           {result.auto_match_count}")
    print(f"Auto-non-match:       {result.auto_non_match_count}")
    print(f"Review queue:         {result.review_count}")
    print(f"Clusters:             {result.cluster_count}")
    print(f"Golden records:       {len(result.golden_records)}")
    print(f"\nSample golden records:")
    for gr in result.golden_records[:3]:
        contributors = [f"{c.source_system}:{c.source_record_id}" for c in gr.contributing_records]
        print(f"  - {gr.master_id}  contribs={contributors}")
        for k, v in gr.canonical.items():
            if v is not None:
                print(f"      {k}: {v}")
    return 0


def _cmd_hermes(args) -> int:
    from hermes.working.semantic_schema_mapper import map_csv_file  # noqa: E402

    proposal = map_csv_file(Path(args.source), domain=args.domain, sample_rows=3)
    print(json.dumps(proposal.to_dict(), indent=2))
    return 0


def _cmd_vesta(args) -> int:
    if args.action == "profile":
        from vesta.working.profiler import profile_records  # noqa: E402
        import csv

        records = []
        with Path(args.source).open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(dict(row))
        report = profile_records(records)
        print(report.summary())
        return 0
    if args.action == "anomaly":
        from vesta.working.anomaly_detector import AnomalyDetector  # noqa: E402
        import csv

        records = []
        with Path(args.source).open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(dict(row))
        id_field = (reader.fieldnames or ["id"])[0]
        det = AnomalyDetector(contamination=args.contamination)
        hits = det.fit_score(records, record_id_field=id_field)
        flagged = sorted([h for h in hits if h.is_anomaly], key=lambda h: h.score)
        for h in flagged:
            print(f"  id={h.record_id}  score={h.score:+.4f}")
        return 0
    print(f"Unknown vesta action: {args.action}")
    return 1


def _cmd_hephaestus(args) -> int:
    from hephaestus.working.pipeline import MasteringPipeline  # noqa: E402
    from hermes.working.ingestion_pipeline import run_asset_demo  # noqa: E402

    if args.domain != "asset":
        print("Only 'asset' is pre-wired.")
        return 1
    canonical_records = run_asset_demo()
    records = [r.canonical for r in canonical_records]
    sources = [r.source_system for r in canonical_records]
    record_ids = [r.source_record_id for r in canonical_records]
    pipeline = MasteringPipeline(domain=args.domain)
    result = pipeline.run(records, sources=sources, record_ids=record_ids)
    print(json.dumps(
        {
            "summary": {
                "input_records": result.input_record_count,
                "candidate_pairs": result.candidate_pair_count,
                "auto_match": result.auto_match_count,
                "review": result.review_count,
                "auto_non_match": result.auto_non_match_count,
                "cluster_count": result.cluster_count,
            },
            "golden_records": [g.to_dict() for g in result.golden_records],
        },
        indent=2,
        default=str,
    ))
    return 0


def _cmd_sample_data(_args) -> int:
    from shared.sample_data.generate_sample_data import main as gen_main  # noqa: E402
    gen_main()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="damiq",
        description="D.A.M.I.M.I.Q. — Data Architecture for MDM, Integration, Migration, & Intelligence Quality",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    run_p = sub.add_parser("run", help="Run end-to-end pipeline (HERMES → VESTA → HEPHAESTUS)")
    run_p.add_argument("--domain", default="asset")
    run_p.add_argument("--pipeline", default="full", choices=["full"])
    run_p.set_defaults(fn=_cmd_run)

    hermes_p = sub.add_parser("hermes", help="HERMES — schema mapping")
    hermes_p.add_argument("--source", required=True)
    hermes_p.add_argument("--domain", required=True)
    hermes_p.set_defaults(fn=_cmd_hermes)

    vesta_p = sub.add_parser("vesta", help="VESTA — profile / anomaly")
    vesta_p.add_argument("--action", choices=["profile", "anomaly"], required=True)
    vesta_p.add_argument("--source", required=True)
    vesta_p.add_argument("--contamination", type=float, default=0.05)
    vesta_p.set_defaults(fn=_cmd_vesta)

    heph_p = sub.add_parser("hephaestus", help="HEPHAESTUS — mastering")
    heph_p.add_argument("--domain", default="asset")
    heph_p.set_defaults(fn=_cmd_hephaestus)

    sd_p = sub.add_parser("sample-data", help="Generate dirty sample data")
    sd_p.set_defaults(fn=_cmd_sample_data)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
