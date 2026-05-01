# DAMIQ Master RACI Matrix

The full RACI matrix per Pantheon stage per phase.

`R` = Responsible (does the work)
`A` = Accountable (owns the outcome — only one per row)
`C` = Consulted (input invited)
`I` = Informed (kept in the loop)

> Use this as a starting point. Real programs adjust based on org structure.

---

## HERMES — Integration & Migration

### IMPLEMENT phase

| Activity | CDO | Sponsor | EntArch | MDM Arch | IntArch | DI Dev | Steward | DBA | QA Mgr | Test Eng | Sec Mgr |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Source onboarding | I | I | C | C | A | R | C | C | C | C | C |
| Schema mapping config | I | I | I | C | A | R | **R** | I | I | I | I |
| Migration cutover (CHARON) | I | A | C | C | **R** | R | C | C | C | R | C |
| Reconciliation execution | I | I | I | I | A | R | C | I | C | **R** | I |

### MONITOR phase

| Activity | CDO | Sponsor | IntArch | DI Dev | Steward | ProdSup |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| Ingestion SLA monitoring | I | I | A | R | I | **R** |
| Mapping drift review | I | I | A | C | **R** | I |

---

## VESTA — Data Quality

### IMPLEMENT phase

| Activity | CDO | DomOwner | DQ Dev | MLE | Steward | TestEng |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| Profile every source | I | C | R | C | A | C |
| Define rule library | C | A | R | C | **R** | C |
| Anomaly threshold calibration | I | C | C | A/R | C | C |
| Exception queue UI | I | I | R | I | A | C |

---

## HEPHAESTUS — Mastering

### IMPLEMENT phase

| Activity | DomOwner | MDM Arch | MDM Dev | MLE | Match Reviewer | Steward |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| Blocker tuning | C | A | R | R | C | C |
| Matcher training | C | A | C | **R** | C | C |
| Threshold calibration | C | A | C | **R** | C | C |
| Survivorship policy | A | R | C | C | C | **R** |
| Match-review queue ops | I | I | C | C | **R** | R |

---

## IRIS — Publication

### IMPLEMENT phase

| Activity | RelMgr | PubArch | DI Dev | DownConsumer |
| --- | :-: | :-: | :-: | :-: |
| Per-consumer contract | R | A | C | **R** |
| Publisher implementation | C | A | **R** | I |
| Delivery monitoring | C | A | R | I |
| Contract evolution | A/R | C | C | C |

---

## ATLAS — Reverse Integration

### IMPLEMENT phase

| Activity | SrcOwner | IntArch | DI Dev | Steward |
| --- | :-: | :-: | :-: | :-: |
| Writeback policy | A | C | I | C |
| Adapter implementation | C | A | **R** | I |
| Conflict resolution policy | A | R | C | **R** |
| Conflict triage | C | I | I | **R** |
