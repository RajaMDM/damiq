# Phase: MONITOR

## Objective

Operate the live program with quality SLAs, observability, and incident response.

## Activities

- Track leading indicators per Pantheon stage:
  - HERMES: ingestion success, mapping confidence trend, reconciliation pass rate
  - VESTA: rule pass rate per domain, anomaly trend, exception queue depth
  - HEPHAESTUS: candidate-pair volume, match/review/non-match split, golden-record cardinality
  - IRIS: delivery success rate, dead-letter rate, contract-drift signals
  - ATLAS: writeback success rate, conflict event volume
- Lagging indicators:
  - Downstream incident reduction
  - Steward time-to-resolution
  - Business KPI lift (depends on use case)
- Incident handling: RCA template, post-mortem cadence
- Steward decision tracking — every override is a future training label

## Roles

| Role | Activity |
| --- | --- |
| Production Supervisor | SLA monitoring |
| Data Steward | Exception triage, decision logging |
| ML Engineer | Matcher / anomaly detector drift monitoring |
| Process Owner | Business KPI tracking |
| Release Manager | Contract version stewardship |

## Deliverables

- Live observability dashboards (per Pantheon stage)
- Steward decision log (input to OPTIMIZE phase retraining)
- Monthly quality scorecard
- Incident postmortems
