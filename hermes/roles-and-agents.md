# HERMES — Roles & Multi-Agent Architecture

## Human roles in this stage

| Role | Phase | What they own |
| --- | --- | --- |
| **Integration Architect** | Design | Connector strategy, mapping policy, reconciliation strategy |
| **Source SME** | Discovery + ongoing | Semantics of source fields, format conventions, edge cases |
| **Migration Lead** | One-time (CHARON) | Pattern selection, cutover plan, sign-off |
| **Data Engineer** | Build + run | Connector implementations, pipeline runs, monitoring |
| **Data Steward** | Mapping review | Approves AI-proposed mappings, exception handling |
| **Test / QA** | Migration | Independent reconciliation, regression coverage |

## AI agents (multi-agent vision)

| Agent | Role augmented | Responsibility |
| --- | --- | --- |
| `SchemaInferenceAgent` | Integration Architect, Source SME | Discovers source schema, proposes column-to-canonical mapping |
| `ConnectorScaffoldingAgent` | Data Engineer | Given API specs or sample data, scaffolds a `BaseConnector` adapter |
| `MigrationPlannerAgent` | Migration Lead | Analyzes source size, business calendar, and risk profile; recommends a CHARON pattern |
| `ReconciliationAgent` | Test / QA | Runs and analyzes count/sum/sample compares; surfaces exceptions in plain English |
| `MappingReviewAgent` | Data Steward | Triages low-confidence mappings, asks the steward focused questions, applies decisions |
| `CutoverNarratorAgent` | Migration Lead | Drafts the cutover runbook in plain English from the technical plan |

## How agents collaborate (cross-stage)

```
Source onboarding flow:
  SchemaInferenceAgent → MappingReviewAgent (steward in the loop) →
  ConnectorScaffoldingAgent → IngestionPipeline → VESTA (next stage)

Migration flow (CHARON):
  MigrationPlannerAgent → SchemaInferenceAgent →
  ReconciliationAgent (continuous) → CutoverNarratorAgent
```

The agent surface is exposed through the **MCP server** (`runtimes/mcp/`), so a Claude Code or Hermes-Nous agent can invoke any of the above as a tool.

## Phase rollout

| Phase | What's live |
| --- | --- |
| **1 (today)** | `SchemaInferenceAgent` working (in `semantic_schema_mapper.py`); other agents speced |
| **2** | `MigrationPlannerAgent`, `ReconciliationAgent` working |
| **3** | `MappingReviewAgent` integrated with Streamlit stewardship UI |
| **4** | Full agent orchestration via MCP, multi-agent conversation patterns |
