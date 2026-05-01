# HEPHAESTUS — AI Use Cases

## ✅ Implemented

### 1. Embedding-based blocking
Sentence-transformer embeddings of "blocking text" (composed from key fields) feed an approximate nearest-neighbor lookup. Each record's top-K neighbors become its candidate pairs.

**Architect's brief:**
- **What it does:** Cuts the matching workload from O(N²) to O(N·K) by only comparing each record to its semantic neighbors.
- **Why this approach:** String-key blocking misses fuzzy matches (`Cobalt Industrial Solutions` vs `Cobalt Industrial Solutions Inc`). Embeddings catch them. Approximate-NN keeps it fast.
- **Library choices:** sentence-transformers for embeddings (CPU-friendly, ~80MB). For approximate-NN we use scikit-learn's `NearestNeighbors` (no extra dep) — production should switch to `faiss-cpu` or `hnswlib` for >100K records.
- **Defense brief:** "Embedding blocking buys us recall; we use it as the primary blocker. We layer a deterministic blocker (e.g. exact-match on `serial_number` + `manufacturer`) for the highest-precision pairs and union the candidate sets."

### 2. ML matcher
A gradient-boosted classifier trained on labeled pairs (match / non-match / review). Features are hand-engineered: token overlap, embedding similarity, edit distance, fuzzy-token-set ratio, country-match, type-match, etc.

**Architect's brief:**
- **What it does:** For each candidate pair from blocking, predicts probability they refer to the same entity. Threshold-based decision: high → auto-match, low → auto-non-match, middle → review queue.
- **Why this approach:** Probabilistic record linkage (Fellegi-Sunter) assumes feature independence; in practice matching features are highly correlated, so a classifier that handles interactions outperforms.
- **Library choices:** sklearn's `GradientBoostingClassifier` is the workhorse. Alternatives: XGBoost (slightly faster, extra dep), LightGBM (similar). Logistic regression is simpler but loses to trees on this kind of data.
- **Defense brief:** "We chose gradient-boosted trees because matching features are correlated and non-linear. The model is trained on a labeled seed; the review queue produces new labels that flow into retraining. No black box: we surface SHAP-style feature contributions per match for steward review."

## 📐 Specified

### 3. LLM-as-tiebreaker for review queue
For records the classifier sends to review, an LLM reads both records' full payloads and produces a structured opinion: "Same: yes/no/uncertain" + 2-sentence rationale. The steward sees the opinion alongside the raw evidence.

**Why:** the review queue is the steward's bottleneck. LLM pre-screening (with low cost in the queue context) materially reduces decision time.

### 4. Active learning for matcher retraining
The review queue's steward decisions are the gold-standard labels. Each cycle, fold them into training data; flag clusters where the new model disagrees with old decisions.

**Why:** matching models drift as sources evolve. Active learning keeps them current without manual labeling sprints.

### 5. Survivorship policy inference
Watch the steward's overrides on golden record fields. After N decisions in a domain, propose survivorship policy adjustments: "You overrode `manufacturer` to source-priority `helix_cmms` 24 times — codify?"

**Why:** survivorship rules emerge from steward judgment but rarely get codified. Codifying them eliminates repetitive work.

### 6. Embedding-based ultimate-parent resolution (Counterparty)
For Counterparty mastering, ultimate-parent linkages are buried in semi-structured corporate-structure data. Embed the corporate-structure narratives and cluster by ownership semantics.

## What NOT to do with AI here

- ❌ Don't run an LLM on every candidate pair. Cost and latency. Use the LLM in the review queue, not the hot path.
- ❌ Don't trust the classifier on novel domains without recalibrating. Thresholds drift.
- ❌ Don't auto-merge anything the classifier scored in the review band. The review band exists for a reason.
