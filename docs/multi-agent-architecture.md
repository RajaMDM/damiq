# DAMIQ Multi-Agent Architecture

A view of how AI agents collaborate across the Pantheon stages.

> **Status (Phase 1):** spec + working seed agents per stage (semantic mapper, anomaly detector, LLM rule generator, ML matcher). Full cross-stage orchestration is a Phase 2 deliverable.

## Agent roster across stages

```
                      ┌─────────────────────────────────────────────────────────┐
                      │                  CROSS-STAGE ORCHESTRATOR                │
                      │  (Phase 2 — LangGraph or equivalent agent runtime)       │
                      └────┬─────────────┬─────────────┬──────────────┬──────────┘
                           │             │             │              │
                  ┌────────┴───────┐  ┌──┴──────┐ ┌────┴─────────┐  ┌─┴──────────┐
                  │     HERMES      │  │  VESTA  │ │  HEPHAESTUS  │  │  IRIS+ATLAS │
                  ├─────────────────┤  ├─────────┤ ├──────────────┤  ├────────────┤
                  │ SchemaInfer.    │  │ Profiler│ │ Blocking     │  │ Contract   │
                  │ ConnectorScaff. │  │ RuleGen │ │ Matching     │  │ AudienceR. │
                  │ MigrationPlan.  │  │ Anomaly │ │ MatchReview  │  │ Drift      │
                  │ ReconciliationA │  │ ExcNarr │ │ Survivorship │  │ Conflict   │
                  │ MappingReview   │  │ RuleLib │ │ GoldenRecord │  │ Impact     │
                  │ CutoverNarrator │  │         │ │ PolicyInfer  │  │            │
                  └─────────────────┘  └─────────┘ └──────────────┘  └────────────┘
                                            │
                                            ▼
                                   ┌────────────────┐
                                   │   STEWARD UI   │
                                   │ (Streamlit /   │
                                   │  Copilot Studio│
                                   └────────────────┘
```

## Patterns of agent collaboration

### Pattern 1 — Sequential per-stage
Most common. One agent per stage runs in pipeline order, each consuming the previous's output.

### Pattern 2 — Steward-loop
The agent surfaces a decision (LLM-suggested), the steward approves/rejects via UI, the decision becomes a training label that feeds the next iteration.

### Pattern 3 — Cross-stage handoff
A `MigrationPlannerAgent` (HERMES/CHARON) calls a `ReconciliationAgent` (also HERMES) to validate; if reconciliation flags issues, it calls the `ProfilerAgent` (VESTA) to investigate.

### Pattern 4 — Parallel ensemble
For high-stakes decisions, multiple agents vote independently and a meta-agent reconciles. Example: HEPHAESTUS match decision can have ML matcher + LLM tiebreaker + rule-based matcher voting.

## How to invoke from agentic AI runtimes

The MCP server in `runtimes/mcp/server.py` exposes every Pantheon stage as a tool. Claude Code, Cursor, or a Hermes-Nous setup can:

1. List domains and sample data
2. Run individual stages as tools
3. Compose multi-stage pipelines via the agent's reasoning

Example agent prompt:
> *"Profile shared/sample_data/asset__helix_cmms.csv. Find anomalies. Map its columns to the asset canonical model. Then run mastering on the asset demo. Show me the review queue."*

The agent will call `damiq_vesta_profile`, `damiq_vesta_anomaly_detect`, `damiq_hermes_map_schema`, and `damiq_hephaestus_run` in sequence.

## Phase rollout

| Phase | What's live |
| --- | --- |
| **1 (today)** | Per-stage seed agents working; MCP server callable; cross-stage orchestration is human/agent-mediated through MCP client |
| **2** | LangGraph orchestrator with persistent state; agents collaborate without external orchestration |
| **3** | Active-learning loops feeding agent retraining from steward decisions |
| **4** | Self-tuning agents that propose policy and configuration changes |
