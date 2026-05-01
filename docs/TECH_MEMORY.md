# Technical Memory — D.A.M.I.M.I.Q.

Architectural decisions, patterns used, gotchas, why-nots. For future-me and future Claude.

## Decisions

### D1 — Vendor-neutral, Python-first
**Decision:** Primary implementation in Python; Power Platform as companion track.
**Why:** Python is the lingua franca of data + ML. Vendor neutrality is a positioning choice (no vendor lock-in optics). Power Platform companion serves the large MS-shop audience without dictating implementation.

### D2 — Pantheon as directory names
**Decision:** Each Pantheon stage is a top-level Python package directory named `hermes/`, `vesta/`, etc. Numeric prefixes (`01-hermes/`) considered, rejected because Python prohibits module names starting with digits.
**Implication:** Lifecycle order is conveyed by the README diagram, not directory names.

### D3 — Modular consumption is a first-class requirement
**Decision:** Every Pantheon stage is independently consumable. Imports are scoped, no cross-stage runtime coupling.
**Why:** The user's requirement: "some people can stop at DQ only or integration only." Marketing-wise, this widens the audience.

### D4 — sentence-transformers for embedding
**Decision:** `all-MiniLM-L6-v2` (~80MB).
**Why:** CPU-friendly, fast, well-known. Alternatives considered:
- OpenAI/Anthropic embedding APIs: better quality, network dependency, per-call cost
- BERT-base: heavier, no semantic-search optimization
- larger sentence-transformers models: better but multiple GB

### D5 — Isolation Forest for anomaly detection
**Decision:** sklearn's `IsolationForest` with auto-feature-selection.
**Why:** Workhorse anomaly detector. Deterministic with fixed seed. Alternatives (pyod, LOF) add deps without proportional value at this tier.

### D6 — Gradient Boosted Classifier for matching
**Decision:** sklearn's `GradientBoostingClassifier` with hand-engineered features and a tiny seed training set.
**Why:** Matching features are correlated and non-linear. Logistic regression underperforms. XGBoost/LightGBM are alternatives but add deps; sklearn ships with the rest of the stack.
**Gotcha:** The seed training set is tiny (14 examples). For production, replace with persisted steward decisions. Also: feature interactions with high cardinality columns may need additional engineering — current features are deliberately conservative.

### D7 — MCP server for agentic invocation
**Decision:** Build an MCP server exposing every Pantheon stage as a tool.
**Why:** Agentic AI runtimes (Claude Code, Cursor, Hermes-Nous setups) all converge on MCP. This is the lowest-friction agent integration today.

### D8 — Embedding-based + deterministic blocking, unioned
**Decision:** Two blockers. Embedding-based catches fuzzy matches; deterministic key (e.g. normalized serial number) catches exact matches with sparse text.
**Why:** Pure embedding misses exact-key matches when context is sparse. Pure deterministic misses fuzzy matches. Union balances precision and recall.
**Gotcha:** sklearn's `NearestNeighbors` is fine for small data; for >100K records swap to faiss-cpu or hnswlib.

### D9 — Lazy imports for heavy ML deps
**Decision:** sentence-transformers, scikit-learn, anthropic SDK are imported inside functions, not at module top.
**Why:** Lets the package import cleanly even when heavy deps aren't installed, and reduces cold-start cost when only a subset of stages is used.

### D10 — Fictitious brands only
**Decision:** Sample data uses only fictitious brand names (Lumora, Cresta, Vendara, Northpine, etc.).
**Why:** IP/legal — explicit user policy. Real-brand sample data risks copyright/trademark issues even in obvious satire context.

## Gotchas

### G1 — `MasterMetadata.last_mastered_at` uses `datetime.utcnow()`
Python 3.12 deprecates `datetime.utcnow()`. Migrate to `datetime.now(timezone.utc)` when convenient. Not blocking for now (still works).

### G2 — Phone normalization is naive
`_normalize_phone` strips non-digits except `+`. Doesn't handle international format conversion (e.g. UK 020 → +44 20). For high-quality phone normalization, integrate `phonenumbers` library.

### G3 — Asset survivorship policy hardcodes source priorities
The default policy hardcodes `helix_cmms` > `stratamatter_erp` > `brightline_scada` for some fields. In production, this MUST come from a stewardship-owned config table, not from the code.

### G4 — Anthropic SDK model string
`llm_rule_generator.py` defaults to `claude-sonnet-4-5`. Change as new models ship — keep it as a CLI flag `--model`.

## Why-nots

- **Why not Spark?** Out of scope for the blueprint. Spark integration is a phase-2/3 story; the patterns translate but the working code is single-process Python.
- **Why not GraphQL for the API?** REST is more accessible for the audience. A GraphQL gateway can wrap the REST API later.
- **Why not put the matcher in IRIS too (for downstream-side dedup)?** IRIS is publication; matching is HEPHAESTUS's job. Keep separation of concerns.
- **Why not include real-vendor adapters (Informatica IDMC, Reltio)?** Phase 4. Each adapter is a substantial body of work and most users don't need all of them.
- **Why not bake Velocity / vendor-proprietary methodology in?** IP/legal. The methodology framework here is original synthesis from public sources.
