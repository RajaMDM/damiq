# 🔨 HEPHAESTUS — Mastering & Golden Record

> *Hephaestus is the divine smith. In D.A.M.I.M.I.Q., he is the engine that hammers fragmented source records into golden records.*

**Standalone-consumable.** Use HEPHAESTUS even without HERMES or VESTA. Feed it canonical-shaped records and it'll match, merge, and emit golden records.

---

## What HEPHAESTUS does

The mastering loop:

```
canonical records ──► BLOCKING ──► CANDIDATE PAIRS ──► MATCHING ──► CLUSTERS
                          ▲              │                            │
                          │              │                            ▼
                          │              │                      SURVIVORSHIP
                          │              │                            │
                          │              │                            ▼
                          │              │                     GOLDEN RECORDS
                          │              │                            │
                          │              ▼                            │
                          │          MATCH REVIEW (steward) ──────────┘
                          │              ▲                            │
                          └──────────────┴────────────────────────────┘
```

Five sub-stages:
1. **Blocking** — partition the candidate set so we don't compute O(N²) pair similarities.
2. **Matching** — score candidate pairs as `match` / `non-match` / `review`.
3. **Clustering** — group transitively-matched records into entity clusters.
4. **Survivorship** — choose the winning value for each canonical field across the cluster.
5. **Golden record assembly** — emit the final mastered record with full provenance.

---

## Working code in `working/`

| File | What it does |
| --- | --- |
| `blocking.py` | **AI: working.** Embedding-based blocking using sentence-transformers. |
| `matcher.py` | **AI: working.** ML classifier (gradient boosted trees) over engineered features. |
| `survivorship.py` | Configurable survivorship — most-recent-wins, source-priority, longest-non-null, custom. |
| `golden_record.py` | Assembles the final mastered record from a cluster. |
| `pipeline.py` | Wires blocking + matching + survivorship into a single mastering pass. |

---

## Quick run

```bash
# Run the full mastering pipeline on the asset domain
python -m hephaestus.working.pipeline --domain asset

# Just blocking, just to see candidate pair generation
python -m hephaestus.working.blocking --domain asset
```

## Standalone consumption

```python
from hephaestus.working.pipeline import MasteringPipeline

records = [...]  # list of canonical-shaped dicts (output of HERMES)
pipeline = MasteringPipeline(domain="asset")
result = pipeline.run(records)

print(f"Input: {len(records)}  Golden records: {len(result.golden_records)}")
for gr in result.golden_records[:5]:
    print(gr.master_id, "->", [m.source_record_id for m in gr.contributing_records])
```

---

## Read next

- [`patterns.md`](patterns.md)
- [`ai-use-cases.md`](ai-use-cases.md)
- [`roles-and-agents.md`](roles-and-agents.md)
