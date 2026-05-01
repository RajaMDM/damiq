# ATLAS — Roles & Multi-Agent Architecture

## Human roles

| Role | Phase | What they own |
| --- | --- | --- |
| **Source System Owner** | Governance | Agreement on what fields master can write back |
| **Integration Architect** | Design | Writeback adapter strategy, conflict policy |
| **Conflict Resolver / Steward** | Run-time | Triages writeback conflicts requiring human decisions |
| **Data Engineer** | Build + run | Adapter implementations, monitoring |

## AI agents

| Agent | Role augmented | Responsibility |
| --- | --- | --- |
| `WritebackAdapterAgent` | Data Engineer | Scaffolds writeback adapter from API spec |
| `ConflictExplainerAgent` | Conflict Resolver | Plain-English narration of writeback conflicts |
| `ImpactPredictorAgent` | Source System Owner | Predicts downstream workflow side-effects |
| `ValidationPreflightAgent` | Data Engineer | Simulates writeback against source-side validation |
| `OrderingPlannerAgent` | Integration Architect | Sequences interdependent writebacks |

## Phase rollout

| Phase | What's live |
| --- | --- |
| **1 (today)** | Patterns + agent specs + scaffolding |
| **2** | `ConflictExplainerAgent` + `ValidationPreflightAgent` |
| **3** | `ImpactPredictorAgent` integrated with steward UI |
| **4** | Full agent orchestration via MCP |
