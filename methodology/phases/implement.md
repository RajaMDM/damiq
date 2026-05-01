# Phase: IMPLEMENT

## Objective

Stand up the Pantheon stages, wire sources, master the priority domains, and begin steady-state operation.

## Entry criteria

- All PLAN exit criteria met
- Squad onboarded
- Source-system access confirmed

## Exit criteria

- HERMES connectors live for priority sources
- VESTA rule library committed and approved
- HEPHAESTUS producing golden records meeting quality SLAs
- IRIS contracts signed with first wave of consumers
- ATLAS adapters live for sources that participate in writeback
- Documentation suite (PROJECT_HISTORY, TECH_MEMORY, DEFENSE_BRIEF, ROADMAP) initiated

## Activities (per Pantheon stage)

### HERMES
- Connector implementation per source
- Schema-mapping discovery + steward review
- Migration cutover (where applicable, per CHARON cookbook)
- Reconciliation pipeline live

### VESTA
- Profile every incoming source
- Define rule library (mix of deterministic + LLM-bootstrapped)
- Anomaly detector calibrated on clean baseline
- Exception queue + steward UI live

### HEPHAESTUS
- Blocker tuning (precision/recall trade-off per domain)
- Matcher trained, calibrated thresholds
- Survivorship policy committed
- Match-review queue live

### IRIS
- Audience inventory + per-consumer contracts
- Publishers wired (file/webhook/Kafka/etc.)
- Delivery monitoring + dead-letter

### ATLAS
- Writeback adapters per source
- Conflict policy committed
- Writeback monitoring + steward queue

## Roles

All build and run roles in [`../roles/`](../roles/) are in play.

## Deliverables

- Live pipelines (HERMES → VESTA → HEPHAESTUS → IRIS → ATLAS)
- Rule library, training data, survivorship policy committed
- Stewardship UI in production
- Initial DEFENSE_BRIEF.md committed
- Decommissioning plan for legacy MDM tooling (if replacement project)
