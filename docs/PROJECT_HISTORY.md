# Project History — D.A.M.I.M.I.Q.

A business-readable narrative of how this repo came to be and how it evolves.

## May 1, 2026 — Genesis

D.A.M.I.M.I.Q. was scaffolded as a signature open-source contribution by **Raja Shahnawaz Soni**, a 20+ year Enterprise Data Management practitioner. The motivation: there is no single, vendor-neutral, AI-augmented, lifecycle-complete reference implementation for enterprise data management on the open web. Vendor SDKs, narrow utilities, and slideware exist; a working blueprint does not.

The decision was made to build one — runnable, opinionated, and modular enough that any enterprise can take only the pieces they need.

### Initial scope decisions
- **7 domains** including non-traditional ones (Customer, Product, Vendor, Asset, Location, Employee, Counterparty)
- **5 Pantheon stages** (HERMES, VESTA, HEPHAESTUS, IRIS, ATLAS) with **CHARON** migration cookbook embedded in HERMES
- **Working AI** in HERMES (semantic schema mapping), VESTA (anomaly detection + LLM rule generation), HEPHAESTUS (embedding blocking + ML matching)
- **Specs + scaffolding** in IRIS (publication) and ATLAS (reverse integration)
- **8 runtimes** including MCP server for Claude Code / Hermes-Nous compatibility
- **Power Platform companion track** for Microsoft-centric organizations
- **Original methodology framework** — phases, roles, RACI, deliverables — synthesized from DAMA-DMBOK, CDMC, ISO 8000, PMBOK; no vendor-proprietary content reproduced

### What was built today
- Scaffold + README + SIGNATURE + LICENSE
- 7-domain canonical model (`shared/domain_model.py`)
- Dirty sample data across 5 fictitious brand groups (`shared/sample_data/`)
- HERMES with working semantic schema mapper, source connector, ingestion pipeline, and migration validator
- VESTA with profiler, deterministic DQ engine, Isolation Forest anomaly detector, and Anthropic-LLM-backed rule generator
- HEPHAESTUS with embedding+deterministic blocker, gradient-boosted ML matcher, configurable survivorship policy, and golden record assembly
- IRIS publication patterns + scaffolding `BasePublisher`
- ATLAS reverse-integration patterns + conflict-aware writeback scaffolding
- 8 runtimes (CLI working, FastAPI working, MCP server working, Airflow/Prefect/Dagster wired, Streamlit UI working, Docker Compose ready)
- Power Platform companion: architecture, Dataverse YAML schemas for all 7 domains, Power Automate flow blueprints, AI Builder recipes, Copilot Studio stewardship pattern, deploy guide
- Methodology framework: phases, role taxonomy, RACI, deliverables checklist
- Living-docs suite (this file + TECH_MEMORY, CHANGELOG, DEFENSE_BRIEF, ROADMAP)

### Branding decisions
- Repo brand: **D.A.M.I.M.I.Q.** (Data Architecture for MDM, Integration, Migration, & Intelligence Quality) — the user's choice
- Filesystem slug: `damiq` (dots break shells, paths, search)
- Stage codenames: HERMES, VESTA, HEPHAESTUS, IRIS, ATLAS — Greek pantheon
- Migration sub-pattern: CHARON

### What was *not* built today (and why)
- Full IRIS publishers per channel (Kafka, Service Bus, file drop) — phase 2; channel-specific
- Full ATLAS adapters per source system — phase 2; source-specific
- Live multi-agent orchestrator — phase 2; spec'd in `docs/multi-agent-architecture.md`
- DAMIQ-Certified Practitioner program content — phase 3
- Vendor-specific adapters (Informatica IDMC, Reltio, Stibo, Profisee) — phase 4

## What's next

See [`ROADMAP.md`](ROADMAP.md).
