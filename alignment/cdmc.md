# DAMIQ ↔ CDMC Alignment

CDMC (**Cloud Data Management Capabilities**) framework, developed by EDM Council, defines 14 capabilities and 37 sub-capabilities focused on cloud-era data management. DAMIQ supports several CDMC controls.

## Capability mapping (selected)

| CDMC Capability | DAMIQ Support | Notes |
| --- | --- | --- |
| **1. Data Cataloguing** | `MasterMetadata`, source-system inventory in `methodology/deliverables/` | Catalog integration is environment-specific; provenance fields support it |
| **2. Data Classification** | Domain model + Power Platform field-level security pattern | Sensitivity classification is wired into the Power Platform companion |
| **3. Entitlement Management** | Power Platform Security Roles in `power-platform/deploy-guide/` | Identity / role mapping documented |
| **4. Data Sovereignty** | Configurable per environment | Pattern: deploy DAMIQ instance per region; metadata supports cross-region lineage |
| **5. Data Quality** | `vesta/` | Full implementation |
| **6. Cost Metrics** | (Phase 2) | Currently informal; Phase 2 will add per-stage cost tagging |
| **7. Data Lineage** | `MasterMetadata.source_systems` + `source_record_ids` + `last_mastered_at` | Provenance is first-class |
| **8. Data Retention** | (Phase 2) | Lifecycle states (`status=suppressed`) support, full retention policy is Phase 2 |
| **9. Privacy Impact Assessments** | Out of scope (DAMIQ defers to enterprise GRC tooling) | |
| **10. Data Sharing Agreements** | `iris/patterns.md` (contract management) | Audience contracts implement the agreement pattern |
| **11. Data Tracing** | Provenance + lineage across HERMES → ATLAS | Round-trip traceability |
| **12. Personal Data Identification** | (Phase 2) | Domain model carries PII candidates; auto-classification is Phase 2 |
| **13. Authoritative Sources** | Survivorship policies + Source-System Inventory | Authoritative-source designation is a methodology deliverable |
| **14. Risk Assessment** | Methodology Risk Register | Templated in `methodology/deliverables/checklist.md` |

## Where DAMIQ adds beyond CDMC

CDMC is a control framework, not an implementation. DAMIQ provides the implementation layer that demonstrates control compliance.

## How to defend "CDMC alignment" in a review

> "DAMIQ supports CDMC controls 1, 2, 3, 5, 7, 10, 11, 13, and 14 with first-class implementation. Controls 4, 6, 8, and 12 are partially supported with Phase 2 enhancements planned. Mapping is documented in `alignment/cdmc.md`."

## What DAMIQ does NOT claim

- DAMIQ is **not formally certified against CDMC**.
- CDMC compliance requires environment-specific evidence; DAMIQ provides the implementation foundation, not the audit trail.
