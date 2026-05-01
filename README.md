# D.A.M.I.M.I.Q.
### **Data Architecture for MDM, Integration, Migration, & Intelligence Quality**
*A modular, AI-augmented, vendor-agnostic data lifecycle blueprint — runnable on your laptop, callable from any agent or orchestrator.*

> *"Anyone can describe a system. I'd rather hand you a working one and say — here, try it."*
> — **Raja Shahnawaz Soni**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![Status](https://img.shields.io/badge/status-active-orange.svg)
![Domains](https://img.shields.io/badge/domains-7-purple.svg)
![Runtimes](https://img.shields.io/badge/runtimes-8-yellow.svg)
![Power Platform](https://img.shields.io/badge/Power_Platform-Dataverse-blueviolet.svg)
![MCP](https://img.shields.io/badge/MCP-server_included-brightgreen.svg)

> 📦 **GitHub slug:** `damiq` &nbsp; · &nbsp; 🗣️ **Pronounce:** *DAM-ick* &nbsp; · &nbsp; 🏷️ **Stages are independently consumable.**

---

## What this is — and why it's not just MDM

Most enterprise data work doesn't happen in MDM. It happens in **integration, migration, data quality, mastering, publication, and writeback**. Each is its own discipline. Each has its own tooling. Each has its own AI use cases.

**D.A.M.I.M.I.Q. is the modular blueprint that ties them together — but lets you take only what you need.**

- Need only Data Quality? Use **VESTA**.
- Need only Integration / Migration? Use **HERMES** (with its **CHARON** migration cookbook).
- Need only the mastering engine? Use **HEPHAESTUS**.
- Need the full lifecycle? Wire them all together via the runtimes.

MDM is the spine that gives the lifecycle discipline — golden records, survivorship, lineage. But you don't have to use the spine to use the limbs.

---

## The Pantheon — six modular components

```
              ┌──────────┐   ┌──────────┐   ┌──────────────┐   ┌──────────┐   ┌──────────┐
   Sources →  │  HERMES  │ → │  VESTA   │ → │ HEPHAESTUS   │ → │   IRIS   │ → │  ATLAS   │ → Sources
              │ Messenger│   │  Hearth  │   │  The Forger  │   │ Rainbow  │   │  Bearer  │
              │          │   │          │   │              │   │          │   │          │
              │ Ingest,  │   │ Profile, │   │  Block,match,│   │ Publish  │   │ Writeback│
              │ map,     │   │ validate,│   │  merge,      │   │ outward  │   │ updates  │
              │ migrate  │   │ cleanse  │   │  survivorship│   │          │   │ to source│
              │ (CHARON) │   │          │   │              │   │          │   │          │
              └────┬─────┘   └────┬─────┘   └──────┬───────┘   └────┬─────┘   └────┬─────┘
                   ▼              ▼                ▼                ▼               ▼
              AI: Semantic   AI: Anomaly      AI: Embedding-    AI: Audience-   AI: Conflict
              schema mapper  detection +      based blocking    aware delivery  resolution +
              + migration    LLM-generated    + ML matcher      + contract      change-impact
              field-recon    DQ rules                            inference      prediction
```

| Codename | Stage | What it does | AI Status | Standalone? |
| --- | --- | --- | --- | --- |
| **HERMES** ([`hermes/`](hermes/)) | Integration + Migration | Source connectors, schema mapping, ingestion, **CHARON** migration patterns | ✅ Working: semantic schema mapper | ✅ Yes |
| **VESTA** ([`vesta/`](vesta/)) | Data Quality | Profile, validate, anomaly-detect, cleanse | ✅ Working: anomaly detector + LLM rule generator | ✅ Yes |
| **HEPHAESTUS** ([`hephaestus/`](hephaestus/)) | Mastering | Block, match, merge, survivorship, golden record | ✅ Working: embedding blocking + ML matcher | ✅ Yes |
| **IRIS** ([`iris/`](iris/)) | Publication | Syndicate golden records to downstream systems | 📐 Specs + scaffolding | ✅ Yes |
| **ATLAS** ([`atlas/`](atlas/)) | Reverse Integration | Write golden record updates back to source systems | 📐 Specs + scaffolding | ✅ Yes |

---

## The 7 domains — including the under-mastered ones

D.A.M.I.M.I.Q. covers traditional and **non-traditional** domains. The non-traditional ones are where most enterprises actually bleed value.

| # | Domain | Type | Why it matters |
| --- | --- | --- | --- |
| 1 | **Customer** | Traditional | Classic — included for completeness |
| 2 | **Product** | Traditional | PIM/MDM crossover |
| 3 | **Vendor** | Traditional | Spend visibility, supplier risk |
| 4 | **Asset / Equipment** ⭐ | Non-traditional | Operations, maintenance, IT inventory — the most under-mastered domain in most enterprises |
| 5 | **Location / Site** ⭐ | Non-traditional | Geospatial mastering, hierarchy resolution |
| 6 | **Employee / Workforce** ⭐ | Non-traditional | HR data fragmented across HRIS, payroll, IAM |
| 7 | **Counterparty / Legal Entity** ⭐ | Non-traditional | FSI/risk, regulatory hierarchies, ultimate-parent resolution |

⭐ = Featured. The runnable HEPHAESTUS pipeline targets **Asset** as the demonstration.

Sample data uses **fictitious** brands designed to look like real enterprise mess: *Lumora Retail*, *Cresta Markets*, *Vendara*, *Northpine Goods*, *Tessellate Logistics*, *Marigold Supply Co*, *Quanton Industrial*, *Helix Foundry*, *Brightline Energy*, *Stratamatter Corp*, *Aldermere Capital*, *Verity Banking*. Dirty data is the point.

---

## How to call D.A.M.I.M.I.Q. — 8 runtimes

Pick the path that matches your stack. Each Pantheon stage is **independently invocable** from every runtime.

| Runtime | When to use | Path |
| --- | --- | --- |
| **CLI** (Click) | Local dev, scripted runs | [`runtimes/cli/`](runtimes/cli/) |
| **REST API** (FastAPI) | Service-oriented integration | [`runtimes/api/`](runtimes/api/) |
| **MCP Server** | Agentic AI runtimes — **Claude Code, Cursor, Hermes (Nous Research)**, any MCP client | [`runtimes/mcp/`](runtimes/mcp/) |
| **Apache Airflow** | Established orchestration shop | [`runtimes/airflow/`](runtimes/airflow/) |
| **Prefect** | Modern Python-first orchestration | [`runtimes/prefect/`](runtimes/prefect/) |
| **Dagster** | Asset-graph thinking | [`runtimes/dagster/`](runtimes/dagster/) |
| **Streamlit UI** | Stewardship workbench, demos | [`runtimes/streamlit/`](runtimes/streamlit/) |
| **Docker Compose** | Self-contained reproducible setup | [`runtimes/docker/`](runtimes/docker/) |
| **Power Platform** | Microsoft shops — Dataverse + Power Automate | [`power-platform/`](power-platform/) |

> 🤖 **Agentic AI invocation:** The MCP server exposes every Pantheon stage as a tool. Wire it into Claude Code or your Hermes-Nous agent and you can say *"profile the asset CSVs and propose DQ rules"* — the agent calls VESTA, surfaces results, and asks what to do next.

---

## Power Platform companion track

For Microsoft-centric organizations, [`power-platform/`](power-platform/) provides a parallel track:

- **Architecture diagrams** — how D.A.M.I.M.I.Q. maps onto Dataverse + Power Automate + AI Builder
- **Dataverse schemas (YAML)** — importable table definitions for all 7 domains
- **Power Automate flow patterns** — step-by-step blueprints for HERMES, VESTA, HEPHAESTUS
- **AI Builder recipes** — pre-built model integrations
- **Copilot Studio stewardship pattern** — natural-language data steward agent
- **Deploy guide** — environment setup, security roles, ALM strategy

---

## Quick start

```bash
# Clone (use the slug)
git clone https://github.com/<your-username>/damiq.git
cd damiq

# Install
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run the end-to-end demo (Asset domain through all stages)
python examples/end_to_end_demo.py

# Or via the CLI
python -m runtimes.cli.damiq run --domain asset --pipeline full

# Or via individual stages — this is the modular pattern
python -m runtimes.cli.damiq vesta --domain asset --action profile
python -m runtimes.cli.damiq hephaestus --domain asset --action match

# Or fire up the MCP server for agentic invocation
python -m runtimes.mcp.server
# Then add to your Claude Code / Cursor / Hermes config (see runtimes/mcp/README.md)
```

LLM-based DQ rule generation needs:
```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

---

## How to navigate

Each Pantheon stage has the same structure — read the README first, then patterns, then AI use cases:

```
<codename>/                  # hermes, vesta, hephaestus, iris, atlas
├── README.md                # What this stage does, plain English
├── patterns.md              # Architecture patterns + trade-offs
├── ai-use-cases.md          # Where AI creates leverage
├── roles-and-agents.md      # Human roles + multi-agent breakdown
└── working/                 # Runnable Python implementations
```

The lifecycle order is preserved by the diagram above (HERMES → VESTA → HEPHAESTUS → IRIS → ATLAS), not by directory naming — Python prohibits module names starting with digits, so there are no `01-` prefixes.

Suggested read order:
1. This README
2. [`docs/architecture/overview.md`](docs/architecture/overview.md)
3. [`docs/DEFENSE_BRIEF.md`](docs/DEFENSE_BRIEF.md) — defending choices in design reviews
4. Whichever Pantheon stage you care about

---

## Living documentation

D.A.M.I.M.I.Q. treats docs as a first-class artifact:

- 📜 **[`docs/PROJECT_HISTORY.md`](docs/PROJECT_HISTORY.md)** — what was built, why, in business terms
- 🧠 **[`docs/TECH_MEMORY.md`](docs/TECH_MEMORY.md)** — architectural decisions, gotchas, why-nots
- 📝 **[`docs/CHANGELOG.md`](docs/CHANGELOG.md)** — meaningful changes with business impact
- 🛡️ **[`docs/DEFENSE_BRIEF.md`](docs/DEFENSE_BRIEF.md)** — defending choices in reviews
- 🗺️ **[`docs/ROADMAP.md`](docs/ROADMAP.md)** — what's next and what unblocks each phase

---

## Who D.A.M.I.M.I.Q. is for

- **Data leaders** defending architecture decisions with working artifacts, not slideware
- **Integration architects** who only need HERMES (with **CHARON** for legacy migration)
- **DQ practitioners** who only need VESTA
- **MDM specialists** who want HEPHAESTUS as a reference matcher
- **Stewards & analysts** who want to see what "AI in data management" actually looks like under the hood
- **Microsoft Power Platform shops** seeking a vendor-neutral pattern adaptable to Dataverse
- **AI agent builders** wiring data pipelines into Claude Code, Cursor, Hermes-Nous setups

Not for: vendor selection guides, magic golden-record buttons, theory-only reading.

---

## Author

**Raja Shahnawaz Soni** — Enterprise Data Management leader (20+ years). MDM, governance, integration, migration, data quality. Builder of working tools.

Other things shipped: BrainDrop, The Data Alchemist, SYNAPTIQ, QualIQ, NumerX. The thread across all of them: **working tools, not frameworks about tools.**

D.A.M.I.M.I.Q. is part of that body of work.

---

## License

MIT — see [LICENSE](LICENSE). Use it, fork it, adapt it, ship something with it. Attribution appreciated.

---

## Tags

`mdm` `master-data-management` `data-quality` `data-governance` `entity-resolution` `golden-record` `data-integration` `data-migration` `data-mastering` `ai-mdm` `power-platform` `dataverse` `airflow` `prefect` `dagster` `streamlit` `fastapi` `mcp-server` `claude-code` `hermes-nous` `sentence-transformers` `record-linkage` `enterprise-architecture` `reference-implementation` `damiq`

---

*See [SIGNATURE.md](SIGNATURE.md) for positioning and the body of work this is part of.*
