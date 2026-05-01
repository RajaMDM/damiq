# DAMIQ on Power Platform — Deploy Guide

A pragmatic step-by-step for standing up the asset domain end-to-end on Power Platform. Other domains follow the same pattern.

## Prerequisites

- Power Platform environment (recommended: dedicated Dataverse environment per DAMIQ instance — Dev / Test / Prod)
- AAD / Entra ID tenant
- Power Platform Plan with Dataverse + Power Automate Premium (premium connectors needed for SQL/Service Bus)
- Optional: AI Builder license, Microsoft Fabric capacity, Azure subscription (for Functions / OpenAI / Service Bus)

## Step 1 — Environment & security roles

1. Create a new Dataverse environment named `DAMIQ-PROD-01` (and Dev / Test).
2. Create the following Security Roles:
   - DAMIQ MDM Architect
   - DAMIQ Data Steward
   - DAMIQ Match Reviewer
   - DAMIQ Source System Owner
   - DAMIQ Production Operator
3. Assign roles per your DAMIQ Methodology RACI ([`methodology/raci/raci-matrix.md`](../../methodology/raci/raci-matrix.md)).

## Step 2 — Build Dataverse schema

For each domain table:

1. In Power Apps maker portal → Tables → New table.
2. Use the schemas from [`../dataverse-schemas/`](../dataverse-schemas/). Build `damiq_asset` from `asset.yaml` first (full schema); use `all-domains.yaml` for the others.
3. Configure Alternate Keys per the YAML.
4. Enable Auditing and Change Tracking.

Also create supporting configuration tables:
- `damiq_schema_mapping`
- `damiq_dq_rule`
- `damiq_dq_exception`
- `damiq_survivorship_policy`
- `damiq_match_review`
- `damiq_anomaly_review`
- `damiq_<domain>_staging` (one per domain)

## Step 3 — Power Automate flows

Build the flows from [`../power-automate-flows/`](../power-automate-flows/):

1. `HERMES Source Ingest` — one per source system
2. `VESTA Validation` — one per domain (Dataverse-triggered)
3. `HEPHAESTUS Master` — one per domain (scheduled)
4. `IRIS Publication` — one per audience contract
5. `ATLAS Writeback` — one per source-system + writeback policy

Tip: build them in Dev environment first, test with sample records, then export the flows as part of a Solution and deploy to Test / Prod via ALM (see Step 6).

## Step 4 — AI components

Choose your path:

- **AI Builder route:** train Prediction model on labeled match pairs. Wire from `HEPHAESTUS Master` flow. See [`../ai-builder-recipes/recipes.md`](../ai-builder-recipes/recipes.md).
- **Azure Function route:** deploy the Python `hephaestus.working.pipeline` and `vesta.working.anomaly_detector` as Azure Functions. Power Automate calls them via HTTP. Trade-off: more compute, more control.
- **Hybrid:** AI Builder for matching, Functions for anomaly detection.

## Step 5 — Steward Copilot

Build the Copilot Studio agent per [`../copilot-studio/steward-copilot.md`](../copilot-studio/steward-copilot.md).

## Step 6 — ALM (Application Lifecycle Management)

- Source-control your Power Platform Solution exports (.zip) in Git.
- Use **Power Platform Pipelines** OR **Azure DevOps** with the Power Platform Build Tools to deploy across Dev → Test → Prod.
- Configuration data (mapping rules, DQ rules, survivorship policies) goes into **Configuration Migration Tool** packages, also Git-versioned.

## Step 7 — Microsoft Fabric integration (optional)

- Enable **Dataverse Link to Fabric** in your environment.
- Mastered tables become available as OneLake mirrors automatically.
- Build Power BI reports against the mirrored tables for golden-record analytics.

## Step 8 — Operations

- Monitor Power Automate flow runs via the maker portal or Application Insights.
- Set up Teams notifications for high-severity DQ exceptions.
- Schedule monthly DQ scorecards from Fabric / Power BI.

## Cost rough order of magnitude

| Tier | Monthly | Notes |
| --- | --- | --- |
| Starter (Dev only, low volume) | $400-800 | Dataverse + Power Automate per-user |
| Production (single domain) | $2-6K | Adds AI Builder, premium connectors, light Fabric |
| Production (multi-domain, Fabric) | $8-25K | Full Fabric capacity, multi-environment ALM |

Validate with Microsoft pricing — these are 2026 rough orientations.
