# Demo — Power Automate (Power Platform companion)

30 minutes (most of which is one-time environment setup).

## Prerequisites

- Power Platform environment with Dataverse + Power Automate Premium
- AAD access
- Optional: AI Builder license for the matching path

## Walkthrough — bottle this up

1. **Create the Dataverse `damiq_asset` table** from [`power-platform/dataverse-schemas/asset.yaml`](../power-platform/dataverse-schemas/asset.yaml). 5-10 minutes in the maker portal.

2. **Create supporting tables** (`damiq_<domain>_staging`, `damiq_dq_rule`, `damiq_match_review`, etc.) per [`power-platform/deploy-guide/deploy.md`](../power-platform/deploy-guide/deploy.md). 10 minutes.

3. **Build the HERMES Source Ingest flow** from [`power-platform/power-automate-flows/hermes-ingest.md`](../power-platform/power-automate-flows/hermes-ingest.md). Pick a source — for the demo, pick a SharePoint list with a few rows of asset data.

4. **Build the VESTA Validation flow** from [`power-platform/power-automate-flows/vesta-validate.md`](../power-platform/power-automate-flows/vesta-validate.md). Wire it to trigger on staging-row-added.

5. **Build the HEPHAESTUS Master flow**. The matching step calls either AI Builder Prediction (no-code) or an Azure Function running the DAMIQ Python matcher (more control).

6. **Trigger the HERMES flow**. Watch the chain: HERMES populates staging → VESTA validates → HEPHAESTUS masters → golden record appears in `damiq_asset`.

## What this demonstrates

The same Pantheon, the same lifecycle, the same role taxonomy — implemented in Microsoft tooling. A DAMIQ-shaped program lives equally well in Power Platform as in Python.
