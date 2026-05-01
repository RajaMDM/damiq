# 🔥 VESTA — Data Quality

> *Vesta keeps the hearth fire alive. In D.A.M.I.M.I.Q., she keeps the data clean.*

**Standalone-consumable.** You can use VESTA without the rest of D.A.M.I.M.I.Q. Plug it into any pipeline that needs profiling, validation, anomaly detection, or LLM-assisted DQ rule generation.

---

## What VESTA does

VESTA is the data quality stage. Its job is to:

1. **Profile** incoming data — understand distributions, value sets, completeness, types.
2. **Validate** against rules — both deterministic (regex, range, referential) and ML/LLM-assisted (anomaly, semantic).
3. **Anomaly-detect** — flag records that look like outliers vs. their cohort.
4. **Cleanse** — apply deterministic transforms where the rule is unambiguous.
5. **Surface exceptions** — for steward review.

It does **not** do mapping (that's HERMES) or matching (that's HEPHAESTUS).

---

## Working code in `working/`

| File | What it does |
| --- | --- |
| `profiler.py` | Column-level statistics: completeness, cardinality, top values, type guess. |
| `dq_engine.py` | Deterministic rule engine. Supports regex, range, referential, custom Python rules. |
| `anomaly_detector.py` | **AI: working.** Isolation Forest over numeric + encoded categorical columns. |
| `llm_rule_generator.py` | **AI: working.** Calls Anthropic API to propose DQ rules from sample data. |

---

## Quick run

```bash
# Profile a CSV
python -m vesta.working.profiler --source shared/sample_data/asset__helix_cmms.csv

# Detect anomalies in numeric columns
python -m vesta.working.anomaly_detector --source shared/sample_data/asset__helix_cmms.csv

# Have an LLM propose DQ rules from your sample data (requires ANTHROPIC_API_KEY)
python -m vesta.working.llm_rule_generator --source shared/sample_data/asset__helix_cmms.csv --domain asset
```

## Standalone consumption

```python
from vesta.working.profiler import profile_records
from vesta.working.dq_engine import DqEngine, regex_rule, range_rule

# Profile
report = profile_records(my_records)
print(report.summary())

# Apply DQ rules
engine = DqEngine([
    regex_rule("email", r"^[^@]+@[^@]+\.[^@]+$"),
    range_rule("purchase_cost", min_=0, max_=10_000_000),
])
result = engine.run(my_records)
```

---

## Read next

- [`patterns.md`](patterns.md)
- [`ai-use-cases.md`](ai-use-cases.md)
- [`roles-and-agents.md`](roles-and-agents.md)
