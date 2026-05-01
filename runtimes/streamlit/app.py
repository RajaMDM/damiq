"""
DAMIQ Streamlit stewardship UI.

Lightweight workbench for stewards to:
    - Load a sample CSV
    - Run VESTA profile + anomaly detection
    - Run HEPHAESTUS asset demo
    - Inspect golden records and the review queue

Run:
    pip install streamlit pandas
    streamlit run runtimes/streamlit/app.py

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

try:
    import pandas as pd
    import streamlit as st
except ImportError as exc:
    raise RuntimeError("Install with: pip install streamlit pandas") from exc


SAMPLE_DIR = _REPO_ROOT / "shared" / "sample_data"


def main() -> None:
    st.set_page_config(page_title="DAMIQ Steward", layout="wide")
    st.title("DAMIQ Steward Workbench")
    st.caption("D.A.M.I.M.I.Q. — Data Architecture for MDM, Integration, Migration, & Intelligence Quality")
    st.caption("By Raja Shahnawaz Soni")

    tab_profile, tab_anomaly, tab_master = st.tabs(["VESTA Profile", "VESTA Anomaly", "HEPHAESTUS Master"])

    csv_files = sorted(p.name for p in SAMPLE_DIR.glob("*.csv"))

    with tab_profile:
        st.header("VESTA — Profile a source")
        chosen = st.selectbox("Sample CSV", csv_files, key="profile_csv")
        if st.button("Profile", key="profile_btn"):
            from vesta.working.profiler import profile_records
            df = pd.read_csv(SAMPLE_DIR / chosen)
            records = df.to_dict(orient="records")
            report = profile_records(records)
            st.metric("Records", report.record_count)
            rows = []
            for c in report.columns:
                rows.append({
                    "column": c.name,
                    "type": c.inferred_type,
                    "completeness%": round(c.completeness * 100, 1),
                    "cardinality": c.cardinality,
                    "top_value": c.top_values[0][0] if c.top_values else "",
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True)

    with tab_anomaly:
        st.header("VESTA — Anomaly detection")
        chosen = st.selectbox("Sample CSV", csv_files, key="anom_csv")
        contamination = st.slider("Contamination (expected anomaly fraction)", 0.01, 0.20, 0.05, 0.01)
        if st.button("Detect", key="anom_btn"):
            from vesta.working.anomaly_detector import AnomalyDetector
            df = pd.read_csv(SAMPLE_DIR / chosen)
            records = df.to_dict(orient="records")
            id_field = df.columns[0]
            det = AnomalyDetector(contamination=contamination)
            hits = det.fit_score(records, record_id_field=id_field)
            flagged = sorted([h for h in hits if h.is_anomaly], key=lambda h: h.score)
            st.metric("Flagged", f"{len(flagged)} / {len(hits)}")
            st.dataframe(
                pd.DataFrame([{"id": h.record_id, "score": round(h.score, 4), **h.feature_summary} for h in flagged]),
                use_container_width=True,
            )

    with tab_master:
        st.header("HEPHAESTUS — Master assets")
        st.caption("Runs HERMES → VESTA → HEPHAESTUS on three fictitious asset sources.")
        if st.button("Run mastering", key="master_btn"):
            from hermes.working.ingestion_pipeline import run_asset_demo
            from hephaestus.working.pipeline import MasteringPipeline
            with st.spinner("Running pipeline..."):
                canonical_records = run_asset_demo()
                records = [r.canonical for r in canonical_records]
                sources = [r.source_system for r in canonical_records]
                record_ids = [r.source_record_id for r in canonical_records]
                pipeline = MasteringPipeline(domain="asset")
                result = pipeline.run(records, sources=sources, record_ids=record_ids)

            cols = st.columns(5)
            cols[0].metric("Input", result.input_record_count)
            cols[1].metric("Pairs", result.candidate_pair_count)
            cols[2].metric("Auto-match", result.auto_match_count)
            cols[3].metric("Review", result.review_count)
            cols[4].metric("Golden", len(result.golden_records))

            st.subheader("Golden Records")
            gr_rows = []
            for gr in result.golden_records:
                contribs = " | ".join(f"{c.source_system}:{c.source_record_id}" for c in gr.contributing_records)
                gr_rows.append({
                    "master_id": gr.master_id,
                    "name": gr.canonical.get("name"),
                    "manufacturer": gr.canonical.get("manufacturer"),
                    "model": gr.canonical.get("model_number"),
                    "contributors": contribs,
                    "confidence": round(gr.match_confidence, 3),
                })
            st.dataframe(pd.DataFrame(gr_rows), use_container_width=True)


if __name__ == "__main__":
    main()
