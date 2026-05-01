# 🌈 IRIS — Publication

> *Iris, rainbow-messenger of the gods. In D.A.M.I.M.I.Q., she carries golden records to downstream consumers.*

**Standalone-consumable.** Use IRIS even if your golden record is generated outside DAMIQ — IRIS's contract inference and audience routing patterns work against any canonical record set.

---

## What IRIS does

IRIS handles **how golden records reach downstream consumers**:

1. **Audience modeling** — who consumes what fields, at what cadence, in what format.
2. **Contract management** — schema versioning, deprecation policy, breaking-change handling.
3. **Routing** — pub/sub, file-drop, REST push, database sync — whatever the consumer needs.
4. **Delivery monitoring** — confirmation, retry, dead-letter for failed deliveries.

IRIS does **not** master records (that's HEPHAESTUS) or write back to sources (that's ATLAS).

---

## Status: 📐 Specs + scaffolding

The publication patterns are documented in [`patterns.md`](patterns.md). The AI use cases are in [`ai-use-cases.md`](ai-use-cases.md). A minimal scaffolding implementation is in [`working/publisher.py`](working/publisher.py) — implement against your downstream contracts.

This stage is intentionally lighter on working code than HERMES / VESTA / HEPHAESTUS because:
- Publication is heavily contract-shaped — every downstream consumer wants a different format.
- The valuable IP is in the **patterns** (event-vs-snapshot, push-vs-pull, idempotency, contract evolution) rather than a generic implementation.
- A working MCP-integrated publisher per consumer is part of phase 2.

---

## Read next

- [`patterns.md`](patterns.md)
- [`ai-use-cases.md`](ai-use-cases.md)
- [`roles-and-agents.md`](roles-and-agents.md)
