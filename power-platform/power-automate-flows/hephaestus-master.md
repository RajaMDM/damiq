# Power Automate Flow — HEPHAESTUS Master

**Pantheon Stage:** HEPHAESTUS
**Trigger:** Schedule (e.g. every 15 min) — pull validated staging records and master them

## Flow design

```
[Trigger: schedule]
   │
   ▼
[Pull validated staging] (status='validated' OR 'annotated')
   │
   ▼
[Call Azure Function 'damiq-hephaestus'] (passes the staging records)
       │
       ├── Function performs:
       │     1. Blocking (sentence-transformers + serial-key)
       │     2. Matching (gradient-boosted classifier)
       │     3. Clustering (union-find)
       │     4. Survivorship (per policy from damiq_survivorship_policy)
       │     5. Golden record assembly
       │
       ▼ Returns: list of (master_id, golden_record_dict, contributors, confidence)
   │
   ▼
[For each golden record]
   ├── Upsert into damiq_<domain> (master)
   ├── Update merged-into pointers for retired duplicates
   ├── Mark contributing source records' staging rows as 'mastered'
   ├── If confidence < threshold OR is in review band → enqueue in damiq_match_review
   ▼
[Trigger IRIS publication flow]
```

## Why Azure Function

Power Automate is excellent at orchestration but not at numerical ML work. The Function:

- Runs the sentence-transformers model (cached in Function memory)
- Runs the gradient-boosted classifier
- Returns deterministic output to Power Automate, which handles all Dataverse writes

## AI Builder alternative

If you prefer no-code AI: use **AI Builder Prediction** trained on your match labels. Less control over feature engineering but no Azure Function required. Trade-off: AI Builder credit cost vs. Function compute cost.

## Survivorship policy table — `damiq_survivorship_policy`

| Field | Type | Notes |
| --- | --- | --- |
| domain | string | |
| field | string | |
| strategy | optionset | most_recent / longest_non_null / source_priority / mode / custom |
| parameters_json | memo | E.g. priority order for source_priority |
| approved_by | lookup | |
| approved_at | datetime | |

## Match review queue UI

Implement as Power Apps Model-Driven app over `damiq_match_review`. Each row has: A's payload, B's payload, model confidence, AI Builder/LLM tiebreaker opinion, accept/reject buttons.
