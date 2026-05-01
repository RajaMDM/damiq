# DAMIQ Architecture Overview

## The lifecycle

```
                          ┌───────────────── DAMIQ ─────────────────┐
                          │                                          │
   Source A ──┐           │  HERMES → VESTA → HEPHAESTUS → IRIS      │ ──► Downstream X
   Source B ──┼─ ingest ──┤  ▲           │           │           │   │ ──► Downstream Y
   Source C ──┘           │  │      validation     master     publish│ ──► Downstream Z
                          │  │           │           │               │
                          │  │           ▼           │               │
                          │  │      anomaly +      golden            │
                          │  │      LLM rules     records            │
                          │  │                       │               │
                          │  └───── ATLAS (writeback) ───────────────┤
                          │                                          │
                          └──────────────────────────────────────────┘
```

## Component responsibilities

| Component | Responsibility | Boundary |
| --- | --- | --- |
| HERMES | Move data + map schemas | Does NOT validate (VESTA's job) |
| VESTA | Validate + cleanse + flag | Does NOT match (HEPHAESTUS's job) |
| HEPHAESTUS | Match + merge + survive | Does NOT publish (IRIS's job) |
| IRIS | Syndicate to consumers | Does NOT writeback to sources (ATLAS's job) |
| ATLAS | Writeback to sources | Does NOT decide what to write (HEPHAESTUS's job) |

The strict separation lets each stage be replaced independently. Use one without the others if your shop already has the others covered.

## Cross-cutting concerns

| Concern | Where it lives |
| --- | --- |
| **Identity / provenance** | `shared/domain_model.py:MasterMetadata` — every record carries source IDs, contributing systems, mastering timestamp, status |
| **Logging** | `shared/utils/logger.py` — single configured logger per stage |
| **Domain models** | `shared/domain_model.py` — pydantic models for all 7 domains |
| **Sample data** | `shared/sample_data/` — fictitious-brand CSVs |
| **Configuration** | TODO in Phase 2 — currently config is in code |

## Data flow on a single record

1. **Source CSV row** → `SourceRecord{source_system, source_record_id, payload}`
2. → HERMES `IngestionPipeline.stream_canonical()` → `CanonicalRecord{domain, source_system, source_record_id, canonical, unmapped}`
3. → VESTA `DqEngine.run()` + `AnomalyDetector.fit_score()` → annotated record + `RuleViolation[]` + `AnomalyHit`
4. → HEPHAESTUS `MasteringPipeline.run()`:
   - Blocking → candidate pairs
   - Matching → `MatchDecision[]`
   - Clustering → cluster groups
   - Survivorship → field-level winners
   - Assembly → `GoldenRecord{master_id, canonical, contributing_records, match_confidence}`
5. → IRIS publisher → `PublicationEnvelope` to consumer
6. → ATLAS writeback → conflict-aware update to source system

## Multi-agent overlay

See [`multi-agent-architecture.md`](multi-agent-architecture.md). Each stage's `roles-and-agents.md` documents the per-stage agents. The cross-stage agent orchestration is described globally.

## Where AI fits (summary)

| Stage | AI ✅ working | AI 📐 specified |
| --- | --- | --- |
| HERMES | semantic schema mapper | sample-data classification, transform code generation, connector scaffolding |
| VESTA | anomaly detector + LLM rule generator | drift detection, exception summarization, rule library dedup |
| HEPHAESTUS | embedding blocking + ML matcher | LLM-as-tiebreaker, active learning, survivorship policy inference |
| IRIS | (specified) | audience-aware delivery, contract drift detection, schema diff narration, consumer impact prediction |
| ATLAS | (specified) | conflict explanation, change-impact prediction, validation pre-flight, ordering planner |
