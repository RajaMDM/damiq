# DAMIQ on Power Platform — Architecture

## Pantheon → Microsoft mapping

| Pantheon Stage | Power Platform Component(s) |
| --- | --- |
| **HERMES** (Integration / Migration) | Power Automate cloud flows + custom connectors (REST/SQL/Dataverse) + Azure Data Factory for high-volume |
| **VESTA** (Data Quality) | Dataverse business rules + Power Automate validation flows + AI Builder Prediction + Azure Functions for heavy DQ |
| **HEPHAESTUS** (Mastering) | AI Builder Match (preview/custom) + Dataverse Alternate Keys + Power Automate orchestrator + Azure ML for ML matcher |
| **IRIS** (Publication) | Dataverse Webhooks + Service Bus + Power Automate to downstream connectors |
| **ATLAS** (Reverse Integration) | Power Automate writeback flows + Dataverse virtual tables for source-side projection |

## End-to-end logical architecture

```
   Source A ──┐                                                                ┌──► Downstream X
   Source B ──┼─► Power Automate ─► Dataverse ──► AI Builder + Azure ML ──► Dataverse ──┼──► Downstream Y
   Source C ──┘   (HERMES)         (Staging)     (HEPHAESTUS Match/Merge)  (Golden)     └──► Service Bus ─► Z
                       │                                                       │
                       ▼                                                       ▼
                  Validation flows                                      Power Automate
                  + AI Builder                                          ATLAS writeback
                  (VESTA)                                               flows back to A/B/C
                       │
                       ▼
                  Steward Copilot Studio ─► Dataverse golden records (interactive)
```

## Identity and security

- **AAD / Entra ID** — every flow runs as a service principal or with the steward's identity
- **Dataverse Security Roles** — per Pantheon role (Steward, Architect, Match Reviewer, Source Owner, etc.)
- **Field-level security** for PII (Customer, Employee, Counterparty)
- **Audit** — Dataverse audit log on every change to a master record

## Performance considerations

- Power Automate has cloud-flow limits (action count per run, timeouts). For >10K records per run, push the heavy lifting to Azure Functions or Data Factory and use Power Automate as orchestrator only.
- AI Builder Prediction has model invocation cost — batch where possible.
- Azure Service Bus is the right backbone for high-throughput IRIS publication.

## Microsoft Fabric integration

Once golden records are in Dataverse:
- Use **Dataverse → Synapse Link** (or Fabric Link) to pipe golden records into OneLake
- Build Power BI reports on top of OneLake mirrored Dataverse
- Use Fabric Notebooks for advanced analytics on master data

This is how DAMIQ delivers analytics-ready data without exposing Dataverse directly to BI consumers.

## Cost considerations (rough orientation)

| Component | Cost driver |
| --- | --- |
| Dataverse capacity | Storage GB + API call rate |
| Power Automate | Per-user or per-flow plan; premium connectors charged extra |
| AI Builder | Credits-based; prediction calls and model training |
| Azure Service Bus | Tier (Basic/Standard/Premium) + message volume |
| Azure Functions | Compute time + executions |
| Microsoft Fabric | Capacity units (F-SKU) |

For a single-domain (e.g. asset) DAMIQ deployment for a mid-size org: budget roughly **$2-6K/month** (Power Platform + Fabric F2/F4) excluding any premium connectors. Validate with Microsoft pricing before committing — pricing changes.
