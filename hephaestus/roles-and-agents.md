# HEPHAESTUS — Roles & Multi-Agent Architecture

## Human roles

| Role | Phase | What they own |
| --- | --- | --- |
| **MDM Architect** | Design | Match/merge model, survivorship policy, golden record schema |
| **Domain Owner** | Strategy | Domain-level definition of "same entity," authoritative-source rules |
| **Match Reviewer / Steward** | Run-time | Triages review queue, makes final decisions on ambiguous pairs |
| **Data Engineer** | Build + run | Pipeline implementation, model training infrastructure |
| **ML Engineer** | Build (specialist) | Matcher feature engineering, threshold calibration, monitoring |

## AI agents

| Agent | Role augmented | Responsibility |
| --- | --- | --- |
| `BlockingAgent` | Data Engineer | Generates candidate pairs using embeddings + deterministic keys |
| `MatchingAgent` | ML Engineer | Scores pairs; emits match / review / non-match decisions |
| `MatchReviewAgent` | Match Reviewer | LLM tiebreaker for review-queue items, with rationale |
| `SurvivorshipAgent` | MDM Architect | Applies survivorship policy; surfaces conflicts |
| `GoldenRecordAgent` | Data Engineer | Assembles final golden record + lineage |
| `PolicyInferenceAgent` | MDM Architect | Watches steward decisions; proposes policy refinements |

## Phase rollout

| Phase | What's live |
| --- | --- |
| **1 (today)** | `BlockingAgent` (embedding-based), `MatchingAgent` (ML classifier), `SurvivorshipAgent` (deterministic policies), `GoldenRecordAgent` (assembly) all working |
| **2** | `MatchReviewAgent` (LLM tiebreaker) integrated with review UI |
| **3** | `PolicyInferenceAgent` watches steward overrides |
| **4** | Full multi-agent orchestration via MCP |
