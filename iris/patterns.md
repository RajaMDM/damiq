# IRIS — Publication Patterns

## Event vs. Snapshot

| Pattern | Use when | Trade-offs |
| --- | --- | --- |
| **Event** (per-change message) | Downstream needs change-aware processing | Higher infrastructure cost, ordering / replay matters |
| **Snapshot** (full set, batch) | Downstream rebuilds state on each cycle | Simpler, but stale between cycles; expensive at high cardinality |
| **Snapshot + change-feed** | Consumers want both modes | Most enterprise-realistic; doubles the contract surface |

## Push vs. Pull

| Pattern | Use when |
| --- | --- |
| **Push** (HTTP webhook, message bus) | Downstream wants real-time, IRIS owns delivery |
| **Pull** (file drop, replication slot) | Downstream owns the polling cadence; lower coupling |

## Contract evolution

The non-negotiable rules:

1. **Additive changes are safe.** New optional fields, new event types — fine.
2. **Removals are versioned.** A field deprecation gets a new schema version; old schema continues to be served until consumers migrate.
3. **Breaking changes get an N-week deprecation window** with consumer-by-consumer sign-off.
4. **No silent semantic changes.** If `customer_status='active'` starts meaning something different, version it.

## Idempotency

Every publication is idempotent on the consumer side via:

- A stable `event_id` (UUID) per event
- A stable `master_id` for snapshot rows
- A `version` or `last_modified_at` for change detection

Consumers must handle replays safely. IRIS guarantees at-least-once delivery, not exactly-once.

## Anti-patterns

- ❌ Pushing the entire pydantic model to every downstream. Curate fields per audience.
- ❌ Letting consumers query the master directly for ad-hoc fields. They will, and you'll lose contract control.
- ❌ Treating publication as fire-and-forget. Track delivery status; have a dead-letter strategy.
- ❌ Versioning by URL only (`/v2/customer`). Use schema-version envelopes inside payloads too.
