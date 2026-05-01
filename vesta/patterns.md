# VESTA — DQ Patterns

## Where VESTA sits

```
HERMES (canonical-shaped records) ──► VESTA (profile + validate + cleanse) ──► HEPHAESTUS
                                              │
                                              └──► Exceptions queue (stewards)
```

VESTA is *not* a passthrough — records that fail must-fix rules don't proceed to mastering. Records with warnings continue but carry the warning into HEPHAESTUS metadata.

## Rule severity model

| Severity | What it means | Routing |
| --- | --- | --- |
| `error` | Must-fix; record cannot proceed to mastering | Exceptions queue, blocks downstream |
| `warning` | Should-fix; record proceeds with annotation | Annotated, downstream-aware |
| `info` | Observation; surfaces in dashboards only | Logged |

## Rule sources

| Origin | Examples | Authority |
| --- | --- | --- |
| **Regulatory** | "Tax ID must match X format for country Y" | Compliance |
| **Business** | "List price must be > 0" | Business owner |
| **Technical** | "Email must be RFC-compliant" | Data Engineering |
| **Empirical (AI-suggested)** | "Phone numbers in this domain are 10-15 digits" | LLM-generated, steward-approved |

## Profiling-first discipline

Every new source goes through **profiling before rules**. You cannot write good rules without seeing the data first.

VESTA's `profiler.py` gives you completeness rates, cardinality, top values, and type guesses. Use the profile to inform rule definition before turning on any blocking rules.

## Anomaly vs. rule

A rule says: "this value is wrong because it violates a known constraint."
An anomaly says: "this value is suspicious because it doesn't look like its cohort."

Both have a place. Rules catch known errors. Anomalies catch unknown errors. Most enterprise DQ programs over-invest in rules and under-invest in anomalies.

## Anti-patterns

- ❌ Writing rules before profiling.
- ❌ Treating warnings as errors. The two-tier model fails when warnings start blocking.
- ❌ Coupling DQ tightly to specific tables. Run rules against canonical-shaped records, not source-shaped ones.
- ❌ Using DQ as a dump for business logic. DQ checks data shape; business logic transforms or makes decisions.
