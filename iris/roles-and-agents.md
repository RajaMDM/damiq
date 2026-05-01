# IRIS — Roles & Multi-Agent Architecture

## Human roles

| Role | Phase | What they own |
| --- | --- | --- |
| **Publication Architect** | Design | Contract strategy, audience model, delivery patterns |
| **Downstream System Owner** | Design + ongoing | Consumer-side contract acceptance, change windows |
| **Data Engineer** | Build + run | Publisher implementation, monitoring |
| **Release Manager** | Change control | Deprecation windows, version cutover sign-off |

## AI agents

| Agent | Role augmented | Responsibility |
| --- | --- | --- |
| `ContractInferenceAgent` | Publication Architect | Proposes per-consumer field subsets and cadence |
| `AudienceRouterAgent` | Data Engineer | Routes outbound payloads to the right consumer + format |
| `ContractDriftAgent` | Publication Architect | Monitors live deliveries vs baseline; alerts on drift |
| `SchemaDiffNarratorAgent` | Release Manager | Generates plain-English release notes |
| `ConsumerImpactAgent` | Release Manager | Ranks consumers by likely impact of proposed changes |

## Phase rollout

| Phase | What's live |
| --- | --- |
| **1 (today)** | Patterns + agent specs + scaffolding |
| **2** | `AudienceRouterAgent` + `ContractDriftAgent` working |
| **3** | `ContractInferenceAgent` integrated with steward UI |
| **4** | Full agent orchestration via MCP |
