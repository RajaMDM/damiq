# CHARON — Migration Cookbook

> *Charon ferries souls across the Styx. CHARON ferries data from legacy to new.*

Migration is integration's harder cousin. It's one-time-ish, high-volume, schema-discovery-heavy, and politically charged (someone's old system is being replaced).

This cookbook covers the four migration patterns that actually survive contact with enterprise reality.

---

## Pattern 1: Big-Bang Cutover

```
[Legacy A] ──extract──► [CHARON staging] ──transform+map──► [Target] ──cutover──► users
                                                                  ▲
                                                              switch on day-X
```

**When:** small system, low transaction volume, tolerable maintenance window.
**Risk:** if anything fails, rollback is expensive.
**Mitigation:** dry-run with full data on day-X-7; full reconciliation; rehearse cutover three times.

## Pattern 2: Parallel Run

```
[Legacy A] ──┐
             ├──► [Target B] (production)
[CHARON]   ──┘
[Legacy A] continues serving writes during validation period
```

Run both systems in parallel for N weeks. Compare outputs end-of-day. Cut over only when reconciliation is clean for K consecutive days.

**When:** business-critical system, low tolerance for risk, dual-cost is acceptable.
**Risk:** drift if updates aren't replicated in both directions during the window.
**Mitigation:** ATLAS-style writeback to keep both systems in sync during parallel.

## Pattern 3: Strangler Fig

```
[Legacy A] ──► [Façade] ──► routes traffic to [Legacy A] OR [Target B] per slice
                                                                                ▲
                                                                          slices migrate
                                                                          one at a time
```

Migrate one entity / one geography / one product line at a time, behind a façade. Legacy shrinks gradually.

**When:** large monolithic legacy, no acceptable cutover window, multi-year migration program.
**Risk:** double-source-of-truth bugs during transition; façade complexity.
**Mitigation:** clear data ownership rules per slice; regular reconciliation per slice.

## Pattern 4: Reverse-ETL-Validated Migration

```
[Legacy A] ──► [CHARON migration to Target B]
                                               ──► [Reverse ETL back into A's read-replica]
                                                       ──► compare: A vs A-replica
```

After migrating to Target B, reverse-ETL the data back into a read-replica of Legacy A and compare row-by-row. Catches data loss that count-based reconciliation misses.

**When:** highest-stakes migrations (regulatory, financial).
**Risk:** complexity is high; reverse-ETL is its own engineering problem.
**Mitigation:** start with sampled rows; broaden coverage as confidence grows.

---

## Reconciliation — the non-negotiable

Every CHARON migration must reconcile on three dimensions:

| Dimension | Check | Tooling |
| --- | --- | --- |
| **Counts** | `count(source) == count(target)` per partition | `migration_validator.py` |
| **Sums / hashes** | Numeric column sum or row-hash equality | `migration_validator.py` |
| **Sample compare** | N random rows match field-by-field after transform | `migration_validator.py` |

A migration without all three reconciliations passing is not done. It's a hypothesis.

---

## CHARON's role-set

| Role | Responsibility |
| --- | --- |
| **Migration Lead** | Pattern selection, cutover plan, sign-off |
| **Source SME** | Data semantics in legacy; what fields actually mean |
| **Target Architect** | Canonical model, target system constraints |
| **Data Steward** | Reconciliation review, exception handling |
| **Test / QA** | Independent reconciliation, regression coverage |

## CHARON's AI agents (multi-agent vision)

| Agent | Job |
| --- | --- |
| `MigrationPlannerAgent` | Reads source schema + size + business calendar; recommends pattern. |
| `SchemaInferenceAgent` | Discovers source schema and proposes mapping (delegates to HERMES `SemanticSchemaMapper`). |
| `ReconciliationAgent` | Runs and analyzes count/sum/sample comparisons; surfaces exceptions. |
| `CutoverNarratorAgent` | Drafts the cutover runbook in plain English from the technical plan. |
