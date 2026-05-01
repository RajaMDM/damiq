# VESTA — Roles & Multi-Agent Architecture

## Human roles

| Role | Phase | What they own |
| --- | --- | --- |
| **DQ Lead** | Strategy | Severity policy, rule lifecycle, KPIs |
| **Domain SME** | Rule definition | Business meaning, edge cases, accept/reject rule proposals |
| **Data Steward** | Run-time | Triages exceptions, approves remediations, blesses rule changes |
| **Data Engineer** | Build + run | Rule engine, profile pipelines, anomaly detector tuning |

## AI agents

| Agent | Role augmented | Responsibility |
| --- | --- | --- |
| `ProfilerAgent` | Data Engineer | Profiles a new source; surfaces "you should look at column X" insights |
| `RuleGeneratorAgent` | Domain SME | Proposes DQ rules from sample data + domain description (LLM-backed) |
| `AnomalyDetectorAgent` | Data Steward | Flags suspicious records, ranks by severity |
| `ExceptionNarratorAgent` | Data Steward | Explains why each exception fired in plain English |
| `RuleLibrarianAgent` | DQ Lead | Detects duplicate / contradictory rules in the library |

## Phase rollout

| Phase | What's live |
| --- | --- |
| **1 (today)** | `AnomalyDetectorAgent` (Isolation Forest) and `RuleGeneratorAgent` (LLM-backed) working; others speced |
| **2** | `ProfilerAgent`, `ExceptionNarratorAgent` working |
| **3** | `RuleLibrarianAgent` integrated; full steward UI in Streamlit |
| **4** | Cross-stage agent orchestration through MCP |
