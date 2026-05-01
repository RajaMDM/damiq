# DAMIQ ↔ DAMA-DMBOK 2 Alignment

A mapping from DAMIQ components to DAMA-DMBOK 2 (Body of Knowledge, Second Edition) Knowledge Areas.

> **DAMA International** publishes the DMBOK as the global reference for data management practices. DAMIQ implements many of DMBOK's knowledge areas as runnable patterns and code.

## Knowledge Area mapping

| DMBOK 2 Knowledge Area | DAMIQ Component(s) | Notes |
| --- | --- | --- |
| **Data Governance** | `methodology/` (RACI, roles, phases) | DAMIQ's role taxonomy + RACI implements DMBOK's governance constructs |
| **Data Architecture** | `docs/architecture/`, `shared/domain_model.py` | Logical and conceptual models for the 7 domains |
| **Data Modeling & Design** | `shared/domain_model.py` | Pydantic canonical models per domain |
| **Data Storage & Operations** | `power-platform/dataverse-schemas/`, `runtimes/docker/` | Persistence patterns + operational deployment |
| **Data Security** | TBD (Phase 2) | Field-level security in Power Platform companion; enterprise IAM integration is Phase 2 |
| **Data Integration & Interoperability** | `hermes/` + `iris/` + `atlas/` | Full integration lifecycle including reverse |
| **Document & Content Management** | Out of scope | DAMIQ focuses on structured data |
| **Reference & Master Data** | `hephaestus/`, `shared/domain_model.py` | The core MDM offering |
| **Data Warehousing & BI** | Power Platform companion (Microsoft Fabric integration) | Light coverage; integrate with Fabric/Synapse for full BI |
| **Metadata** | `MasterMetadata` model + provenance fields | Lineage and provenance are first-class throughout DAMIQ |
| **Data Quality** | `vesta/` | Profiling, validation, anomaly detection, rule generation |

## Process group mapping

DMBOK 2 uses Plan / Develop / Operate / Monitor process groups; DAMIQ Methodology uses Plan / Implement / Monitor / Optimize. Mapping:

| DMBOK 2 | DAMIQ Methodology |
| --- | --- |
| Plan | Plan |
| Develop | Implement |
| Operate | (covered within Implement + Monitor) |
| Monitor | Monitor |
| (closure / continuous improvement) | Optimize |

## Where DAMIQ extends DMBOK

DMBOK is methodology-agnostic about AI. DAMIQ adds:
- **AI use cases per knowledge area** — semantic schema mapping, anomaly detection, LLM-assisted rule generation, ML matching, etc.
- **Multi-agent orchestration** as a first-class architectural concern
- **Vendor-neutral runnable code** — DMBOK doesn't ship code

## How to defend "DMBOK alignment" in a review

> "DAMIQ implements DMBOK 2 Knowledge Areas 6 (Integration), 8 (Reference & Master Data), 11 (Data Quality), and 12 (Metadata) as runnable patterns. Governance and Architecture are addressed through the methodology framework. The mapping is documented in `alignment/dama-dmbok.md`."

## What DAMIQ does NOT claim

- DAMIQ is **not certified by DAMA**.
- DAMIQ does not claim to be a replacement for DMBOK reading; it complements DMBOK as a working reference.
