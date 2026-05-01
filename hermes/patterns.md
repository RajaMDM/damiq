# HERMES Integration Patterns

This is the practitioner's view of integration architectures. Each has its place; the wrong one for your context will hurt.

## 1. Hub-and-Spoke (centralized)

```
   Source A ──┐
   Source B ──┼──► HERMES Hub ──► Canonical model ──► VESTA / HEPHAESTUS
   Source C ──┘
```

**Use when:** small-to-mid number of sources, central governance, batch/scheduled cadence acceptable.
**Trade-off:** hub becomes a single point of failure and a political bottleneck. Latency suffers.

## 2. Federation (virtual)

Source data is queried in place; canonical view is materialized on demand.

**Use when:** sources cannot be moved (regulatory, weight, performance), latency requirements are bounded.
**Trade-off:** complex query pushdown, expensive joins, brittle when sources change. Caching helps but introduces freshness questions.

## 3. Streaming / Event-driven

```
   Source ──CDC──► Kafka ──► HERMES (consumer) ──► Canonical events
```

**Use when:** real-time downstream consumers, high-velocity sources, event-sourced architectures.
**Trade-off:** schema evolution is a discipline; replay and idempotency become first-class concerns.

## 4. Hybrid (the realistic enterprise pattern)

Most enterprises run all three. Batch for legacy ERPs, streaming for digital channels, federation for the systems IT won't let you touch.

**HERMES design choice:** every connector implements the same `BaseConnector` interface. The pipeline doesn't care whether the source is batch CSV, JDBC, or Kafka.

---

## Format and protocol variance

The hard part of integration isn't moving data — it's reconciling that:

- Source A's `cust_id` is text; Source B's is numeric.
- Source A's date is `MM/DD/YYYY`; Source B's is ISO 8601.
- Source A's phone has international format; Source B has 10 digits.
- Source A and Source B disagree on whether "California" is `CA`, `CAL`, or `Calif`.

HERMES addresses this in two layers:

1. **Schema mapping** (which source column → which canonical field) — the AI's job
2. **Type coercion + format normalization** (how to translate the values) — deterministic transforms with optional LLM fallback for ambiguous cases

---

## Anti-patterns

- ❌ Bespoke point-to-point integrations between every pair of systems. N² complexity, dies under its own weight.
- ❌ Treating mapping as a one-time configuration. Sources evolve; mappings rot.
- ❌ Putting DQ rules in HERMES. They belong in VESTA — separating these stages keeps remediation tractable.
- ❌ Tight coupling to a specific message format (e.g., requiring all sources to publish in Avro). Adapter layer first, normalize later.
