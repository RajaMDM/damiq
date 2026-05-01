# Steward Copilot — Conversational Stewardship Agent

A Copilot Studio agent that lets stewards ask natural-language questions and execute approved actions on Dataverse golden records.

## Why this matters

Stewards spend time clicking through Power Apps screens to find records, review exceptions, approve mappings, and adjudicate matches. A Copilot Studio agent on top of the same Dataverse compresses that work into conversation:

- *"Show me asset master records flagged this week."*
- *"What's in the match review queue for the asset domain?"*
- *"Approve the proposed mapping for the helix_cmms source."*
- *"Why did record X go into the exception queue?"*

## Topics to define

| Topic | Trigger phrases | Action |
| --- | --- | --- |
| **List exceptions** | "show exceptions", "what's in the queue" | Dataverse query → list of `damiq_dq_exception` |
| **Show golden record** | "find asset", "show master record" | Search by name / serial → open Dataverse record |
| **Approve mapping** | "approve mapping", "accept proposed mapping" | Update `damiq_schema_mapping.approved_by` |
| **Adjudicate match** | "match these", "merge", "split" | Update `damiq_match_review` decision |
| **Explain rule fire** | "why did this fail" | Lookup rule + violation, narrate via LLM |
| **Propose rule** | "create a rule", "add rule" | Drafts a rule in `damiq_dq_rule` for steward review |

## Generative answer with grounding

For "explain why" questions, ground the Copilot on:

- The Dataverse record(s) in question
- The rule library (`damiq_dq_rule`)
- The match decision (`damiq_match_review`)

Use **Power Platform AI Prompt** action OR **Azure OpenAI** custom action to generate the explanation. The Copilot composes input from Dataverse and presents the LLM's answer.

## Permissions

The Copilot inherits the steward's identity. All Dataverse writes are audited. The Copilot's actions are constrained to the steward's Dataverse Security Role.

## What the Copilot should NOT do (yet)

- Auto-merge records (always require steward confirmation)
- Auto-approve rules above 'warning' severity
- Auto-publish through IRIS (publication is a release-managed event)

## Phased rollout

| Phase | Capability |
| --- | --- |
| 1 | Read-only — list, find, explain |
| 2 | Single-record actions — approve mapping, accept match decision |
| 3 | Multi-record / bulk — bulk approval with confirmation |
| 4 | Full agent orchestration — Copilot calls multiple flows in sequence based on intent |
