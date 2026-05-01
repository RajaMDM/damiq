# DAMIQ Deliverables Checklist

The artifacts an enterprise DAMIQ program produces. Use this as a maturity checklist — your program isn't done until each deliverable exists, is current, and has an owner.

## PLAN phase

- [ ] Program Charter (signed by CDO + Sponsor)
- [ ] Domain Prioritization Matrix
- [ ] Logical Architecture Diagram (Pantheon overlay)
- [ ] Source-System Inventory + Classification (authoritative / contributing / consumer-only)
- [ ] Stewardship Operating Model
- [ ] Master RACI (filled in per stage)
- [ ] Success Metrics Definition (leading + lagging)
- [ ] Risk Register

## IMPLEMENT phase

### HERMES
- [ ] Connector inventory (one row per source)
- [ ] Schema mapping definitions per source (with steward sign-off)
- [ ] CHARON migration plan (if applicable)
- [ ] Reconciliation results (count + sum + sample) for migrations

### VESTA
- [ ] Profile reports per source (one-time + scheduled)
- [ ] Rule library (versioned, severity-tagged)
- [ ] Anomaly detector calibration evidence
- [ ] Exception triage runbook

### HEPHAESTUS
- [ ] Blocker configuration per domain
- [ ] Matcher training data + calibration evidence
- [ ] Survivorship policy per domain (versioned)
- [ ] Match review queue runbook
- [ ] Golden record schema documentation

### IRIS
- [ ] Audience inventory + contracts per consumer
- [ ] Publisher implementation per channel
- [ ] Delivery monitoring + dead-letter strategy
- [ ] Contract evolution policy

### ATLAS
- [ ] Writeback policy per source (signed by Source System Owner)
- [ ] Adapter implementation per source
- [ ] Conflict resolution policy
- [ ] Conflict triage runbook

## Living docs (continuous)

- [ ] [`docs/PROJECT_HISTORY.md`](../../docs/PROJECT_HISTORY.md)
- [ ] [`docs/TECH_MEMORY.md`](../../docs/TECH_MEMORY.md)
- [ ] [`docs/CHANGELOG.md`](../../docs/CHANGELOG.md)
- [ ] [`docs/DEFENSE_BRIEF.md`](../../docs/DEFENSE_BRIEF.md)
- [ ] [`docs/ROADMAP.md`](../../docs/ROADMAP.md)

## MONITOR phase

- [ ] Observability dashboards (per stage)
- [ ] Monthly quality scorecard
- [ ] Steward decision log (feeds OPTIMIZE)
- [ ] Incident postmortems

## OPTIMIZE phase

- [ ] Retrained models (with measured lift)
- [ ] Refined rule library / survivorship / contracts
- [ ] Updated ROADMAP
- [ ] Decommissioning evidence (if applicable)
