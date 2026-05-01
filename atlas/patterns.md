# ATLAS — Reverse Integration Patterns

## Writeback scope decisions

| Pattern | What it writes back | Use when |
| --- | --- | --- |
| **Reference only** | Master ID, no fields | Source needs to know "this record has been mastered" but keeps its own fields |
| **Selective fields** | Specific mastered fields (e.g. canonical name) | Source has agreed which fields the master can override |
| **Full sync** | Entire golden record | Source has been demoted to a presentation layer |

## Conflict resolution

The hard problem: source has changed since master last read. Master writes back. What wins?

| Strategy | When |
| --- | --- |
| **Master wins** | Source has been declared subordinate; mastered values are authoritative |
| **Source wins** | Source has more recent operational truth (rare for mastered fields) |
| **Last-write-wins by timestamp** | Both sides freely write; latest timestamp prevails |
| **Steward review queue** | Disagreement on a high-stakes field; pause writeback, escalate |

ATLAS's working scaffolding emits **conflict events** when it detects writeback collisions. The conflict resolution policy is plugged in per source-system.

## Idempotency on writeback

Every writeback carries:
- `master_id` (stable)
- `last_mastered_at` timestamp
- `expected_source_version` (optimistic concurrency token)

If `expected_source_version` doesn't match what the source actually has, the writeback is rejected and the conflict is queued.

## Anti-patterns

- ❌ Writing back full golden records to systems that didn't agree to be governed by them.
- ❌ Fire-and-forget writeback. Always confirm; always have a dead-letter.
- ❌ Synchronous writeback in the mastering hot path. ATLAS must be async — mastering can't wait for writeback to succeed.
- ❌ Master-wins-by-default without source-owner agreement. Political nightmare.
