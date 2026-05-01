# Power Automate Flow — VESTA Validation

**Pantheon Stage:** VESTA
**Trigger:** Dataverse — when row added/modified to `damiq_<domain>_staging`

## Flow design

```
[Trigger: damiq_<domain>_staging row added]
   │
   ▼
[Lookup applicable rules from damiq_dq_rule]  (filter: domain=<domain>, severity=error)
   │
   ▼
[For each rule]
   │
   ├──► [Switch on rule type]
   │       ├── regex      → [Compose: matches(payload[field], rule.pattern)]
   │       ├── range      → [Compose: payload[field] >= min and <= max]
   │       ├── required   → [Compose: payload[field] is not empty]
   │       ├── value_set  → [Compose: payload[field] in rule.allowed_values]
   │       └── custom     → [Call Azure Function damiq-vesta-custom-rule]
   │
   ▼
[Aggregate violations]
   │
   ├── Has ERROR violations?  → [Update staging row: status='quarantined'] → [Insert into damiq_dq_exception]
   │                          → [Notify steward via Teams]
   ├── Has WARNING violations? → [Update staging row: status='annotated', annotations=...]
   │                           → [Forward to HEPHAESTUS staging]
   └── No violations          → [Update staging row: status='validated']
                              → [Forward to HEPHAESTUS staging]
```

## Anomaly detection (separate flow)

Daily/weekly batch job using AI Builder Prediction or an Azure Function calling `vesta.working.anomaly_detector`. Flagged records go to `damiq_anomaly_review` for steward triage.

## Rule library — `damiq_dq_rule` table

| Field | Type | Notes |
| --- | --- | --- |
| rule_id | string | Unique |
| domain | string | |
| field | string | |
| rule_type | optionset | regex/range/required/value_set/custom |
| parameters_json | memo | Type-specific params |
| severity | optionset | error/warning/info |
| description | string | |
| rationale | memo | Why it exists |
| created_by | lookup | Steward |
| approved_at | datetime | |
| status | optionset | active/draft/retired |
