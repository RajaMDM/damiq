"""
DAMIQ end-to-end demo — HERMES → VESTA → HEPHAESTUS on the asset domain.

Runnable on its own. Run from repo root:

    python examples/end_to_end_demo.py

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))


def main() -> int:
    print("\n" + "=" * 78)
    print(" D.A.M.I.M.I.Q. — End-to-End Demo (Asset domain)")
    print(" by Raja Shahnawaz Soni")
    print("=" * 78)

    # Stage 1: HERMES
    print("\n[1/4] HERMES — Ingesting + mapping three asset sources...")
    from hermes.working.ingestion_pipeline import run_asset_demo
    canonical_records = run_asset_demo()
    records = [r.canonical for r in canonical_records]
    sources = [r.source_system for r in canonical_records]
    record_ids = [r.source_record_id for r in canonical_records]
    print(f"      → {len(records)} canonical-shaped records produced")

    # Stage 2: VESTA — profile only here; rule library is per-domain
    print("\n[2/4] VESTA — Profiling canonical records...")
    from vesta.working.profiler import profile_records
    report = profile_records(records)
    print(f"      → {report.record_count} records profiled across {len(report.columns)} columns")

    # Stage 3: HEPHAESTUS — master
    print("\n[3/4] HEPHAESTUS — Mastering...")
    from hephaestus.working.pipeline import MasteringPipeline
    pipeline = MasteringPipeline(domain="asset")
    result = pipeline.run(records, sources=sources, record_ids=record_ids)
    print(f"      → {len(result.golden_records)} golden records "
          f"(auto-match {result.auto_match_count}, review {result.review_count})")

    # Stage 4: Show output
    print("\n[4/4] Sample golden records:")
    for gr in result.golden_records[:5]:
        contribs = " | ".join(f"{c.source_system}:{c.source_record_id}" for c in gr.contributing_records)
        print(f"\n  master_id     : {gr.master_id}")
        print(f"  contributors  : {contribs}")
        print(f"  confidence    : {gr.match_confidence:.3f}")
        for k in ("name", "manufacturer", "model_number", "serial_number", "asset_class", "lifecycle_state"):
            v = gr.canonical.get(k)
            if v is not None:
                print(f"  {k:<14}: {v}")

    print("\n" + "=" * 78)
    print(" Demo complete.")
    print(f" Input records: {result.input_record_count}")
    print(f" Candidate pairs: {result.candidate_pair_count}")
    print(f" Auto-match: {result.auto_match_count}")
    print(f" Review queue: {result.review_count}")
    print(f" Auto-non-match: {result.auto_non_match_count}")
    print(f" Clusters / golden records: {result.cluster_count}")
    print("=" * 78 + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
