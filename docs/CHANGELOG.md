# Changelog — D.A.M.I.M.I.Q.

Meaningful changes only — not git-commit-level noise.

## [0.1.0] — 2026-05-01 — Genesis

### Added
- Repository scaffolded with `D.A.M.I.M.I.Q.` brand
- Pantheon stages: HERMES, VESTA, HEPHAESTUS, IRIS, ATLAS
- CHARON migration cookbook embedded in HERMES
- 7-domain canonical model (Customer, Product, Vendor, Asset, Location, Employee, Counterparty)
- Dirty sample data across fictitious brand groups
- HERMES: working semantic schema mapper (sentence-transformers), source connector, ingestion pipeline, migration validator
- VESTA: working profiler, DQ engine, Isolation Forest anomaly detector, Anthropic-API rule generator
- HEPHAESTUS: working embedding+deterministic blocker, gradient-boosted ML matcher, configurable survivorship, golden record assembly
- IRIS: publication patterns + scaffolding publisher
- ATLAS: reverse-integration patterns + conflict-aware writeback scaffolding
- 8 runtimes: CLI, FastAPI, MCP server, Airflow DAG, Prefect flow, Dagster assets, Streamlit UI, Docker Compose
- Power Platform companion track (architecture, Dataverse YAML, Power Automate flow specs, AI Builder recipes, Copilot Studio pattern, deploy guide)
- Methodology framework: phases (Plan/Implement/Monitor/Optimize), role taxonomy, RACI matrix, deliverables checklist
- Living-docs suite: PROJECT_HISTORY, TECH_MEMORY, CHANGELOG, DEFENSE_BRIEF, ROADMAP
- Multi-agent architecture per stage and globally
- Alignment with DAMA-DMBOK 2, CDMC, ISO 8000

### Business impact
- A practitioner-grade reference implementation for end-to-end data lifecycle work, ready to be referenced in design reviews, used as scaffolding for client engagements, and adapted for production use.
