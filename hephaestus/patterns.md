# HEPHAESTUS — Mastering Patterns

## Hub vs. Registry vs. Hybrid

| Pattern | What it is | Best for |
| --- | --- | --- |
| **Registry** | Master holds only the cross-reference (linkage); source systems remain authoritative | Fast onboarding, distributed authority, regulatory constraints |
| **Hub** | Master holds the full golden record; sources may be retired or relegated | Single-truth requirements, downstream simplicity |
| **Hybrid (Co-existence)** | Master holds golden record; sources remain operational and receive writebacks via ATLAS | The realistic enterprise pattern |

D.A.M.I.M.I.Q. is built for **hybrid**. The metadata model in `shared/domain_model.py` carries `source_systems` and `source_record_ids` so the master never loses provenance.

## Blocking strategies

| Strategy | Speed | Recall | Use when |
| --- | --- | --- | --- |
| **Standard blocking** (exact-match key) | ⭐⭐⭐⭐ | ⭐⭐ | Strong deterministic key exists (e.g. tax ID + country) |
| **Sorted neighborhood** | ⭐⭐⭐ | ⭐⭐⭐ | Records are sortable by a near-key |
| **Embedding-based** | ⭐⭐ | ⭐⭐⭐⭐ | Rich text fields; fuzzy or multilingual variation |
| **Ensemble** | ⭐⭐ | ⭐⭐⭐⭐⭐ | Production reality — combine 2-3 strategies |

D.A.M.I.M.I.Q.'s working `blocking.py` uses **embedding-based** as the primary, with cheap string keys as a fallback. Production use should ensemble.

## Matching approaches

| Approach | Pros | Cons |
| --- | --- | --- |
| **Rule-based** | Auditable, deterministic, no training data needed | Brittle, hand-tuning is endless |
| **Probabilistic (Fellegi-Sunter)** | Established theory, training-light | Assumes feature independence (often false) |
| **ML classifier** | High accuracy, handles complex feature interactions | Requires labeled match/non-match training data |
| **LLM-as-matcher** | Reads context like a human | Cost, latency, non-determinism — only viable on review queue |

D.A.M.I.M.I.Q.'s `matcher.py` is **ML classifier** (gradient boosted) with hand-engineered features. Labeled training data is included as a small seed in `training_data.json`; production deployments should expand this.

## Survivorship strategies

Per-field policy. The default rules:

| Strategy | When to use |
| --- | --- |
| **Most recent** | Time-stamped fields where freshness wins (status, contact info) |
| **Source priority** | When some sources are authoritative for a field (HRIS for `hire_date`) |
| **Longest non-null** | When more-complete-is-better (description fields, addresses) |
| **Highest frequency** | When agreement among multiple sources is signal (canonical name) |
| **Custom callback** | Anything bespoke (e.g., regulatory rule for legal name) |

Field-level survivorship policy is data architecture, not code. Survivorship rules belong in a stewardship-owned config, not buried in a function.

## Anti-patterns

- ❌ "All-fields-must-match" matchers. Real-world dupes diverge on minor fields.
- ❌ Survivorship by "last record wins" globally. Loses good data on every cycle.
- ❌ No match-review queue. Some pairs need human eyes — assume 1-5% of clusters land here.
- ❌ Hard-coded blocking keys. They rot as data evolves.
