# DAMIQ Role Taxonomy

A practitioner-grade taxonomy of human roles for end-to-end DAMIQ programs. Each role has a name, a one-line definition, and Pantheon-stage involvement.

> **Provenance.** This taxonomy synthesizes role definitions from DAMA-DMBOK 2, PMBOK, and twenty years of enterprise practitioner experience. It does not reproduce vendor-specific role catalogues.

---

## Strategic / Sponsorship

| Role | Definition | HERMES | VESTA | HEPH. | IRIS | ATLAS |
| --- | --- | :-: | :-: | :-: | :-: | :-: |
| **Chief Data Officer (CDO)** | Accountable for enterprise data strategy and outcomes | I | I | I | I | I |
| **Project Sponsor** | Owns business outcomes, budget, executive escalation | I | I | I | I | I |
| **Domain Owner** | Per-domain authority on definition, scope, success | C | C | A | C | C |

## Architecture

| Role | Definition | HERMES | VESTA | HEPH. | IRIS | ATLAS |
| --- | --- | :-: | :-: | :-: | :-: | :-: |
| **Enterprise Architect** | Connects DAMIQ to enterprise architecture | C | C | C | C | C |
| **Enterprise Information Architect** | End-to-end information model | A | A | A | A | A |
| **MDM / Solution Architect** | Owns DAMIQ Pantheon design | R | R | A/R | R | R |
| **Integration Architect** | HERMES + ATLAS patterns | A/R | C | I | C | A/R |
| **Data Architect** | Canonical models, persistence | C | C | A | C | C |
| **Process Architect** | Business-process integration | I | I | C | C | C |

## Build

| Role | Definition | HERMES | VESTA | HEPH. | IRIS | ATLAS |
| --- | --- | :-: | :-: | :-: | :-: | :-: |
| **Data Integration Developer** | HERMES + ATLAS implementations | R | I | I | I | R |
| **Data Quality Developer** | VESTA rule + engine implementation | I | R | I | I | I |
| **MDM Hub Developer** | HEPHAESTUS implementation | I | I | R | I | I |
| **Application Specialist** | Source/target system integration | R | I | I | R | R |
| **UI Developer** | Stewardship UIs | I | C | C | I | C |
| **ML Engineer** | Matcher / anomaly tuning | C | R | R | I | I |

## Run + Govern

| Role | Definition | HERMES | VESTA | HEPH. | IRIS | ATLAS |
| --- | --- | :-: | :-: | :-: | :-: | :-: |
| **Data Steward / DQ Steward** | Daily quality gatekeeping | C | R | R | C | R |
| **Match Reviewer** | HEPHAESTUS review queue | I | I | R | I | I |
| **Metadata Manager** | Catalog + lineage | C | C | C | C | C |
| **Process Owner** | Owns process the data serves | I | C | C | C | C |
| **Release Manager** | Schema/contract version stewardship | C | C | C | A | C |

## Operate

| Role | Definition | HERMES | VESTA | HEPH. | IRIS | ATLAS |
| --- | --- | :-: | :-: | :-: | :-: | :-: |
| **Database Administrator** | Physical persistence | R | R | R | R | R |
| **Network Administrator** | Connectivity | R | I | I | R | R |
| **Security Manager** | Access controls | C | C | C | C | C |
| **Production Supervisor** | Operational SLAs | A | A | A | A | A |
| **System Operator** | Incident response | R | R | R | R | R |

## Verify

| Role | Definition | HERMES | VESTA | HEPH. | IRIS | ATLAS |
| --- | --- | :-: | :-: | :-: | :-: | :-: |
| **UAT Test Lead** | Coordinates UAT | C | C | C | C | C |
| **QA Manager** | QA strategy | A | A | A | A | A |
| **Test Engineer** | Automated + exploratory testing | R | R | R | R | R |

---

## Multi-agent overlay

Each human role has a corresponding AI agent (where leverage exists) defined in:
- [`hermes/roles-and-agents.md`](../../hermes/roles-and-agents.md)
- [`vesta/roles-and-agents.md`](../../vesta/roles-and-agents.md)
- [`hephaestus/roles-and-agents.md`](../../hephaestus/roles-and-agents.md)
- [`iris/roles-and-agents.md`](../../iris/roles-and-agents.md)
- [`atlas/roles-and-agents.md`](../../atlas/roles-and-agents.md)

The multi-agent architecture pattern is defined in [`docs/multi-agent-architecture.md`](../../docs/multi-agent-architecture.md).
