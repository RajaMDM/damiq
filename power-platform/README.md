# DAMIQ on Power Platform

A parallel implementation track for Microsoft-centric organizations. Maps the DAMIQ Pantheon onto:

- **Dataverse** — canonical models + master records storage
- **Power Automate** — orchestration + workflow (HERMES, VESTA, IRIS, ATLAS)
- **AI Builder** — matching + classification (HEPHAESTUS, VESTA)
- **Copilot Studio** — conversational stewardship UI
- **Microsoft Fabric** — analytics on golden records

## Why a Power Platform track

Many enterprises run their data platforms on Microsoft 365 + Dataverse. They want the DAMIQ patterns but with low-code execution, AAD identity, and Microsoft-native governance.

This track gives them the same Pantheon, same domain model, same role taxonomy — implemented with Microsoft tooling.

## What's in here

| Directory | Content |
| --- | --- |
| [`architecture/`](architecture/) | High-level diagrams + component-by-component mapping |
| [`dataverse-schemas/`](dataverse-schemas/) | Importable Dataverse table schemas (YAML) for all 7 domains |
| [`power-automate-flows/`](power-automate-flows/) | Step-by-step blueprints for HERMES / VESTA / HEPHAESTUS / IRIS / ATLAS flows |
| [`ai-builder-recipes/`](ai-builder-recipes/) | AI Builder patterns: prediction, form processing, category classification |
| [`copilot-studio/`](copilot-studio/) | Conversational stewardship Copilot Studio agent design |
| [`deploy-guide/`](deploy-guide/) | Environment setup, security roles, ALM strategy |

## Honest scope

This track is **architecture + specs + importable schemas** — not a packaged Power Platform solution (.zip). Building a packaged solution requires Power Platform Solution Studio export and is environment-specific. The schemas and flow specs here are the source of truth; an admin can import or hand-build from them.
