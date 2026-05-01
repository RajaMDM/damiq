# DAMIQ Methodology Framework

A practitioner-grade methodology for delivering D.A.M.I.M.I.Q. programs end-to-end.

> **Provenance.** This framework is an *original synthesis* drawing on publicly available frameworks: DAMA-DMBOK 2 (data management body of knowledge), CDMC (Cloud Data Management Capabilities), ISO 8000 (data quality), PMBOK (project management), and twenty years of enterprise practitioner experience by the author.
>
> Industry methodologies such as Informatica Velocity, IBM IGC frameworks, and SAP MDG implementation guides exist and are excellent. This framework does not reproduce or paraphrase any vendor-proprietary content; it is built ground-up from public reference material and lived practice.

---

## The four phases

```
   PLAN  ───►  IMPLEMENT  ───►  MONITOR  ───►  OPTIMIZE
                                                  │
                                                  └─► back to PLAN (next iteration)
```

Each phase has objectives, entry/exit criteria, deliverables, and roles. See the per-phase docs:

- [`phases/plan.md`](phases/plan.md)
- [`phases/implement.md`](phases/implement.md)
- [`phases/monitor.md`](phases/monitor.md)
- [`phases/optimize.md`](phases/optimize.md)

---

## The role taxonomy

A complete cast of human roles for an enterprise DAMIQ program. See [`roles/`](roles/) for the per-role definitions.

### Strategic / Sponsorship
- **Chief Data Officer (CDO)** — accountable for the data strategy
- **Project Sponsor** — accountable for outcomes and budget
- **Domain Owner** (per domain) — accountable for the canonical definition

### Architecture
- **Enterprise Architect** — links DAMIQ to the wider enterprise architecture
- **Enterprise Information Architect** — owns the information model end-to-end
- **MDM / Solution Architect** — owns DAMIQ's design across the Pantheon
- **Integration Architect** — owns HERMES + ATLAS patterns
- **Data Architect** — owns canonical models + persistence
- **Process Architect** — owns business-process integration

### Build
- **Data Integration Developer** — connectors, pipelines (HERMES + ATLAS)
- **Data Quality Developer** — DQ rules and engines (VESTA)
- **MDM Hub Developer** — mastering implementations (HEPHAESTUS)
- **Application Specialist** — source-system + target integration
- **UI Developer** — stewardship and steward UIs
- **ML Engineer** — matcher tuning, embedding pipelines

### Run + Govern
- **Data Steward / DQ Steward** — quality gatekeeping, exception handling
- **Match Reviewer** — adjudicates HEPHAESTUS review queue
- **Metadata Manager** — owns the metadata catalog + lineage
- **Process Owner** — owns the business process the data serves
- **Release Manager** — coordinates contract / schema versioning

### Operate
- **Database Administrator** — physical store
- **Network Administrator** — connectivity
- **Security Manager** — access controls, KYC integration
- **Production Supervisor** — operational SLAs
- **System Operator** — incident response

### Verify
- **User Acceptance Test Lead** — UAT coordination
- **Quality Assurance Manager** — QA strategy
- **Test Engineer** — automated and exploratory testing

---

## RACI per phase per Pantheon stage

See [`raci/`](raci/) for the full matrix. Sample (HERMES, IMPLEMENT phase):

| Activity | CDO | Sponsor | MDM Arch | Int. Arch | Steward | DI Dev | Test Eng |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Connector design | I | I | C | **A/R** | C | R | C |
| Schema mapping config | I | I | C | A | **R** | R | C |
| Migration cutover plan | A | I | C | **R** | C | R | C |
| Reconciliation execution | I | I | I | A | C | R | **R** |

`R` = Responsible, `A` = Accountable, `C` = Consulted, `I` = Informed.

---

## Deliverables

The expected artifacts for a DAMIQ program — by phase and stage. See [`deliverables/`](deliverables/) for templates and checklists.

---

## How this framework relates to industry frameworks

| Framework | What it covers | How DAMIQ relates |
| --- | --- | --- |
| **DAMA-DMBOK 2** | Body of knowledge across all data management disciplines | DAMIQ implements DMBOK's Data Quality, MDM, Integration knowledge areas |
| **CDMC** | Cloud-era capabilities (sovereignty, classification, lineage) | DAMIQ's metadata model + provenance fields enable CDMC controls |
| **ISO 8000** | Data quality standard | VESTA implements 8000-style profiling and validation |
| **PMBOK** | Project management process groups | DAMIQ phases align with Initiating/Planning/Executing/Monitoring/Closing |

---

## See also

- [`alignment/dama-dmbok.md`](../alignment/dama-dmbok.md) — section-by-section mapping to DMBOK 2
- [`alignment/cdmc.md`](../alignment/cdmc.md) — control mapping
- [`alignment/iso-8000.md`](../alignment/iso-8000.md) — DQ standard mapping
