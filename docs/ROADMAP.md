# Roadmap — D.A.M.I.M.I.Q.

## Phase 1 — Genesis (✅ shipped 2026-05-01)

- 5 Pantheon stages with working code in HERMES / VESTA / HEPHAESTUS, specs in IRIS / ATLAS
- 7-domain canonical model
- Sample data with fictitious brands
- 8 runtimes (CLI, FastAPI, MCP server, Airflow, Prefect, Dagster, Streamlit, Docker)
- Power Platform companion track
- Methodology framework
- Living docs suite + alignment docs

## Phase 2 — Working multi-agent + UI

**Trigger:** Phase 1 has been used in 2-3 real engagements OR the repo has 50+ stars.

- Working multi-agent orchestrator across stages (LangGraph or similar)
- `MatchReviewAgent` (LLM tiebreaker) integrated with steward UI
- `ContractInferenceAgent` for IRIS, working
- `ConflictExplainerAgent` for ATLAS, working
- Full Streamlit stewardship UI: exception triage, match review, mapping approval
- Asciinema GIF demos per runtime
- IRIS publishers for at least 2 channels (file drop + REST webhook)
- ATLAS adapters for at least 1 source (in-memory + REST)

## Phase 3 — DAMIQ-Certified Practitioner program + community

**Trigger:** External practitioners contributing.

- DAMIQ-Certified Practitioner curriculum + assessment
- Public badge program
- Quarterly "DAMIQ in Practice" content series
- Community contribution guidelines + governance
- Alignment partnership outreach (DAMA chapters, CDMC working group)

## Phase 4 — Vendor adapters + scale

**Trigger:** Enterprise pull.

- Adapters for Informatica IDMC, Reltio, Stibo Step, Profisee, Semarchy
- Spark / Databricks runtime
- Microsoft Fabric mirroring + Power BI dashboards out of the box
- Multi-tenant DAMIQ orchestrator
- Production-grade observability (OpenTelemetry traces per stage)
- Performance benchmarks at 1M, 10M, 100M record scale

---

## Currently blocked

- Phase 2 multi-agent orchestrator: deferred until Phase 1 lands and gets feedback
- Vendor adapters: blocked on access / partnership conversations

## Trigger points

- **"Move to Spark/Databricks runtime":** when a real client has >10M records per domain and Python single-process can't keep up
- **"Build the certification program":** when external contributors start requesting it
- **"Add another domain":** when a real engagement requires a non-listed domain (e.g. Recipe/Formula, Skill/Competency, Contract)
