# IRIS — AI Use Cases

## 📐 Specified

### 1. Audience-aware delivery
Given a downstream consumer's documented use case, an LLM proposes which subset of golden-record fields they need and which cadence (event/snapshot/hybrid) suits them. Steward reviews and persists as a contract.

**Why:** consumer onboarding repeatedly asks "what fields do you need?" Most consumers don't know in advance. LLM-assisted contract proposals jumpstart the conversation with concrete options.

### 2. Contract drift detection
Embed each consumer's last-N-deliveries' payload signatures; alert when the live contract starts producing payloads with materially different shape than recent baseline.

**Why:** silent contract drift is a leading cause of downstream breakage. Continuous fingerprinting + alerting pre-empts incidents.

### 3. Schema diff narrator
When a contract version changes, an LLM produces a plain-English release note: *"Added field X; deprecated field Y; field Z's allowed values now include 'on_leave'."*

**Why:** consumers don't read schema diffs. They read release notes.

### 4. Consumer impact prediction
Given a proposed change, an LLM ranks downstream consumers by likely impact based on their recent payload patterns and contract history.

**Why:** not every consumer cares about every field. Targeting your communication and migration support pays back.

### 5. Pub/sub topic recommendation
Given a publication contract, recommend a topic-naming convention and partitioning strategy that matches the consumer access pattern.

## What NOT to do with AI here

- ❌ Don't autonomously change contracts based on AI suggestions. Contracts are governed.
- ❌ Don't AI-generate downstream consumer code. The bug surface is too large; let consumers own their own contracts.
