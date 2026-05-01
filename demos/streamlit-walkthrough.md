# Demo — Stewardship UI (Streamlit)

5 minutes. Demonstrates the steward workbench.

## Setup

```bash
pip install streamlit pandas
streamlit run runtimes/streamlit/app.py
```

Streamlit opens at http://localhost:8501.

## Walkthrough

### Tab 1 — VESTA Profile

1. Pick `asset__helix_cmms.csv` from the dropdown.
2. Click **Profile**.
3. See a table of columns with type, completeness, cardinality, top value.

### Tab 2 — VESTA Anomaly

1. Pick `asset__helix_cmms.csv`.
2. Adjust the contamination slider to 10%.
3. Click **Detect**.
4. See flagged records with isolation scores.

### Tab 3 — HEPHAESTUS Master

1. Click **Run mastering**.
2. Watch the spinner.
3. See metric cards: Input / Pairs / Auto-match / Review / Golden.
4. Browse the golden records table — each row shows the master, its contributors, and the match confidence.

## What this demonstrates

A steward can use this workbench to:
- Profile any source CSV
- Find suspicious records to investigate
- Run mastering and inspect the output

Phase 2 will add: exception triage, match-review queue with accept/reject buttons, mapping approval workflow, in-app rule editing.
