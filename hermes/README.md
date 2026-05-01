# 🪽 HERMES — Integration & Migration

> *The messenger of the gods. In D.A.M.I.M.I.Q., the messenger between source systems and the canonical model.*

**Standalone-consumable.** You can use HERMES alone — no MDM spine required. Plug it into any pipeline that needs schema-aware ingestion, source-to-target mapping, or migration tooling.

---

## What HERMES does

HERMES handles **everything between source systems and the canonical domain model**:

1. **Ingestion** — connectors for batch (CSV, JDBC, S3), streaming (Kafka, EventHubs), and pull-based APIs
2. **Schema mapping** — match source columns to canonical fields, handle format variance, type coercion
3. **Migration (CHARON cookbook)** — one-time legacy-to-new-system data movement, with reconciliation and rollback patterns
4. **Lineage capture** — every record carries provenance into VESTA / HEPHAESTUS

It does **not** do quality checks (that's VESTA), matching (HEPHAESTUS), or downstream publication (IRIS).

---

## CHARON — the migration cookbook

CHARON (the ferryman) is HERMES's migration sub-pattern. Migration differs from steady-state integration:

| Aspect | Integration (HERMES default) | Migration (CHARON) |
| --- | --- | --- |
| Cadence | Continuous / scheduled | One-time (or one-time + tail) |
| Volume profile | Steady, bounded per cycle | Burst — full historical load |
| Reconciliation | Per-batch | End-to-end count + sum + sample compare |
| Rollback | Idempotent reprocess | Cutover with rollback plan |
| Schema | Already mapped | Discovery + mapping is part of the work |

See [`charon-migration-cookbook.md`](charon-migration-cookbook.md) for patterns: parallel run, big-bang cutover, strangler fig, and reverse-ETL-validated migration.

---

## Working code in `working/`

| File | What it does |
| --- | --- |
| `semantic_schema_mapper.py` | **AI: working.** Embedding-based mapping of source columns to canonical fields. Uses sentence-transformers. |
| `source_connector.py` | Base connector + CSV implementation. Pluggable for JDBC, Kafka, etc. |
| `ingestion_pipeline.py` | Orchestrates connector → mapper → canonical model output. |
| `migration_validator.py` | CHARON reconciliation utility — count/sum/sample compare across source and target. |

---

## Quick run

```bash
# Map source columns to canonical Asset fields using the AI mapper
python -m 01-hermes.working.semantic_schema_mapper \
    --source shared/sample_data/asset__helix_cmms.csv \
    --domain asset

# Run the full ingestion pipeline for the asset domain
python -m 01-hermes.working.ingestion_pipeline --domain asset
```

---

## Standalone consumption — using only HERMES

If your shop already has DQ, mastering, or publication tooling but you need an AI-driven schema mapper or a migration cookbook:

```python
from 01_hermes.working.semantic_schema_mapper import SemanticSchemaMapper

mapper = SemanticSchemaMapper(canonical_domain="asset")
mapping = mapper.propose_mapping(source_columns=["asset_no", "serial_num", "site_code"])
# {'asset_no': 'asset_tag', 'serial_num': 'serial_number', 'site_code': 'location_id'}
```

That's it. You're using HERMES, you're not using D.A.M.I.M.I.Q.'s MDM spine.

---

## Read next

- [`patterns.md`](patterns.md) — integration patterns: hub, federation, virtualization, hybrid
- [`charon-migration-cookbook.md`](charon-migration-cookbook.md) — migration patterns
- [`ai-use-cases.md`](ai-use-cases.md) — where AI creates leverage in this stage
- [`roles-and-agents.md`](roles-and-agents.md) — human roles + AI agents per phase
