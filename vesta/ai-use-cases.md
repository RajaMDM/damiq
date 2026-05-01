# VESTA — AI Use Cases

## ✅ Implemented

### 1. Anomaly detection (Isolation Forest)
Numeric + label-encoded categorical columns fed into scikit-learn's `IsolationForest`. Records with isolation score below threshold are flagged.

**Architect's brief:**
- **What it does:** Identifies records that "don't look like their cohort." E.g., an Asset with `purchase_cost = 47500` when 95% of similar assets are `< 5000` becomes an anomaly.
- **Why this library:** sklearn's `IsolationForest` is the workhorse anomaly detector. CPU-friendly, no GPU required, deterministic with a fixed seed. Alternatives: `pyod` (heavier, more algorithms), Local Outlier Factor (good but slower for large data), DBSCAN-based (parameter-sensitive).
- **Logic flow:** Numeric columns are scaled; categoricals are label-encoded. The model is fit on the cohort. `decision_function` gives an anomaly score; threshold yields the flag. Threshold is configurable.
- **Defense brief:** "We use Isolation Forest because it scales well, is unsupervised, and is interpretable enough for stewards to investigate. Threshold is set on a held-out clean sample, not arbitrarily."

### 2. LLM-based DQ rule generation
Calls the Anthropic API (Claude) with a domain description and sample data, and asks for proposed validation rules. Output is structured JSON the steward reviews and accepts/rejects.

**Architect's brief:**
- **What it does:** Bootstraps a DQ rule library for a new domain. Steward provides 20-50 sample records and a one-line domain description; the LLM proposes 5-15 rules covering format, range, completeness, and referential checks.
- **Why this approach:** Rule libraries are time-consuming to author. LLMs are good at this *as a starting point* — they produce reasonable, often-imperfect rules that a human refines. Never accept LLM-generated rules without review.
- **Why Anthropic Claude vs. alternatives:** Claude excels at structured output and reasoning over tabular data. Alternatives: GPT-4 (comparable; choose based on your stack), Gemini (also viable), open models (Llama, Mistral via Together/Anyscale — cheaper, less reliable on structured output). The code is easily portable; we use Anthropic because that's the SDK we ship with.
- **Defense brief:** "LLM-suggested rules are bootstrapping accelerators, not authoritative. Every rule is reviewed by a steward before it goes live. We log the suggestion + the steward's decision for audit."

## 📐 Specified — implementable next

### 3. Auto-generated cleansing transforms
Given a value pattern (e.g. `+1-415-555-0188`) and a target shape (e.g. E.164 `+14155550188`), an LLM proposes a deterministic transform. The transform is committed as code, not run at inference time.

### 4. Statistical drift detection
Compare today's column distribution to a 30-day rolling baseline. KS-test or Wasserstein distance flags significant shifts. Triggers steward review.

### 5. Semantic deduplication of rules
LLM-assisted dedup of overlapping rules in a large rule library. "Rule A is logically a subset of Rule B; consolidate?"

### 6. Plain-English exception summarization
For each record in the exceptions queue, an LLM generates a one-line steward-friendly explanation: *"Phone format violates UK convention; expected 11 digits, got 9."*

## What NOT to do with AI here

- ❌ Don't run an LLM on every record at scale. Cost and latency suffer. LLMs go in *rule generation* and *exception summarization* paths, not the hot validation path.
- ❌ Don't trust AI-flagged anomalies as ground truth. They are signals, not verdicts. Always pair with steward review.
- ❌ Don't let AI-generated rules go live without review. This is non-negotiable.
