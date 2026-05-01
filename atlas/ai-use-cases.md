# ATLAS — AI Use Cases

## 📐 Specified

### 1. Conflict resolution explainability
When a writeback conflict occurs, an LLM compares the two record states and produces a steward-friendly summary: *"Source has `phone` updated 3 hours ago; master has older value. Conflict on phone field."*

### 2. Change-impact prediction
Before writing back, an LLM (or rules engine + LLM hybrid) predicts which downstream operational workflows in the source system will be triggered by the change. Steward sees the impact before approving.

### 3. Source-side validation pre-flight
Before writeback, simulate the write against a model of the source-side validation rules. Many wasted writebacks fail because the source itself rejects them.

### 4. Auto-generated source adapters
Given the source system's API/spec, scaffold a writeback adapter implementing the ATLAS contract.

### 5. Writeback ordering optimization
When multiple writebacks need to land in dependent order (e.g. parent counterparty before child), an LLM proposes an execution graph.

## What NOT to do with AI here

- ❌ Don't auto-resolve conflicts on high-stakes fields (legal name, sanctions status, status flags). LLM-assisted; never LLM-final.
- ❌ Don't run an LLM in the synchronous writeback path.
