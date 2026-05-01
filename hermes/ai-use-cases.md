# HERMES — AI Use Cases

Where AI actually moves the needle in integration and migration. No magic-wand claims.

## ✅ Implemented in `working/`

### 1. Semantic schema mapping
Embedding-based mapping of source columns onto canonical fields.

**Why this matters:** Hand-mapping schemas is the single biggest cost in onboarding a new source. A naive matcher fails on `cust_id` ↔ `customer_id` (similar) but also fails on `site_code` ↔ `location_id` (different surface, same meaning). Embedding similarity over column names + sample values catches the second case.

**Implementation:** `semantic_schema_mapper.py` — sentence-transformers `all-MiniLM-L6-v2`, cosine similarity, configurable threshold.

**Architect's brief:**
- **What it does:** Given a source's column names and a few sample values, proposes which canonical field each column maps to, with a confidence score.
- **Why this library:** sentence-transformers is the de-facto open-source library for sentence embeddings. `all-MiniLM-L6-v2` is small (~80MB), fast on CPU, and good enough for column-name semantic similarity. Alternatives: OpenAI/Anthropic embedding APIs (better quality, costs per call, network dependency); BERT direct (heavier, no semantic-search optimization).
- **Logic flow:** Source columns and canonical fields are each embedded as descriptive strings (column name + sample values + canonical field's docstring). Cosine similarity gives a score matrix. Threshold + Hungarian assignment yields a one-to-one mapping. Items below threshold are flagged for human review.
- **What to say in a review:** "We use semantic embeddings rather than string-distance because string distance fails on synonyms (`asset_no` ↔ `tag_id`). Embeddings catch them. Threshold is configurable; below it, the steward reviews."

## 📐 Specified — implementable next

### 2. Sample-data classification
Given a column with no name (or a meaningless one like `field_42`), classify what it likely contains: email, phone, postal code, currency, etc.

**Why:** legacy migrations regularly produce nameless or cryptic columns. ML classifier on column statistics + regex profiling + LLM tie-breaker.

### 3. Migration field reconciliation (CHARON)
Detect when source-to-target field mappings drift over time by comparing distribution and value-set fingerprints.

**Why:** mappings are not static. Source systems get re-modeled, columns get repurposed. Catching drift in production prevents downstream contamination.

### 4. LLM-assisted transform code generation
Source: `"phone": "+1-415-555-0188"`. Target: `phone: "4155550188"`. LLM proposes the transform code, human approves, code becomes deterministic.

**Why:** writing transform code is repetitive and error-prone. LLMs are good at it, but only with human-in-the-loop verification — never run LLM-generated transforms without review.

### 5. Auto-generated connector adapters
Given an OpenAPI spec or sample API responses, LLM scaffolds a connector adapter implementing the `BaseConnector` interface.

**Why:** new source onboarding is the heaviest manual cost. Spec → adapter is a structured task LLMs do well.

---

## What NOT to do with AI here

- ❌ Don't trust an LLM to do real-time format normalization at scale. Cost, latency, and determinism all suffer. Use LLMs to *generate* transforms; run the transforms deterministically.
- ❌ Don't rely on AI for type coercion. A deterministic rule (`int → str`, `string → date with format X`) is faster, cheaper, more auditable.
- ❌ Don't skip the human-in-the-loop step. Auto-applied AI mappings are how garbage gets into your golden record.
