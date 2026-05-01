# Defense Brief — D.A.M.I.M.I.Q.

Talking points for defending design choices in architecture reviews, client conversations, and technical interviews.

## Q: Why build a new framework? DMBOK exists. Velocity exists.

**A:** DMBOK is a body of knowledge — vocabulary and reference architectures, no working code. Vendor methodologies (Velocity, IGC frameworks) are excellent but vendor-bound and proprietary. DAMIQ fills the gap: a vendor-neutral, **runnable** reference implementation with AI use cases at each lifecycle stage. It's not a competitor to DMBOK or Velocity; it's complementary — it's the working reference DMBOK doesn't ship, with no vendor lock-in.

## Q: Why Python over Java/C# for the working code?

**A:** Three reasons:
1. Python is the de facto language for data + ML; sentence-transformers, sklearn, pandas, all canonical here.
2. The audience (data architects, stewards, ML engineers) reads Python more readily than Java.
3. The Power Platform companion track gives Microsoft-shop teams the same patterns expressed in Dataverse + Power Automate, so we don't lose the C#/.NET audience.

## Q: Why sentence-transformers over OpenAI/Anthropic embedding APIs?

**A:** Three reasons:
1. **No network dependency** — runs offline, runs in air-gapped environments common in regulated sectors.
2. **No per-call cost** — embedding millions of records is free (compute aside).
3. **Determinism** — fixed weights, fixed output. APIs change models, sometimes silently.
For higher-quality semantic similarity, swap in any embedding provider — the SemanticSchemaMapper takes a model name; cosine similarity is API-agnostic.

## Q: Why an LLM in the rule generator but not in matching?

**A:** Different latency/cost profiles:
- Rule generation runs **once per domain** (or once per quarter as rule library evolves). LLM cost is amortized over thousands of records validated by those rules.
- Matching runs **per record pair** — millions of times in production. LLM-per-pair would be cost-prohibitive and add unacceptable latency. ML classifier is the right hot-path tool. LLM has a place in the *review queue* (low volume, high value), not the hot path.

## Q: Why gradient-boosted trees over a neural matcher?

**A:** Matching features are heavily engineered (token-set ratio, edit distance, key matches). For tabular feature spaces with strong signal-rich features, GBT outperforms NNs at lower training data volume. NNs win when features must be learned from raw text — but here we *have* good features, so we use them.

## Q: Why Hermes (Nous) integration mentioned alongside Claude Code?

**A:** Multiple agentic AI runtimes are converging on MCP. By exposing DAMIQ as an MCP server, we get Claude Code, Cursor, and Hermes-Nous compatibility in one shot. The MCP standard is the right abstraction; investing in it once gives us multi-runtime support.

## Q: Why "non-traditional domains" emphasis? Most MDM is still Customer/Product.

**A:** Most MDM **content** is Customer/Product. Most enterprise pain is Asset, Location, Employee, Counterparty. The under-mastered domains are where the ROI is highest because nobody's solved them yet. DAMIQ is positioned to be useful where existing material is silent.

## Q: Why fictitious brand names in the sample data?

**A:** Legal/IP discipline. Using real brand names — even in obvious example/satire context — creates copyright and trademark risk. The fictitious brands look enterprise-real (deliberate naming style) without exposing the project to risk.

## Q: How do you defend the Power Platform companion track?

**A:** Microsoft-centric enterprises are a large audience. The Pantheon translates one-for-one onto Dataverse + Power Automate + AI Builder + Copilot Studio. The companion track is honest about scope: it's architecture + schemas + flow specs, not a packaged solution (.zip) — packaging is environment-specific and best done by the implementer.

## Q: How does DAMIQ handle scale?

**A:** The blueprint is single-process Python. For production scale:
- Replace `sklearn.NearestNeighbors` with `faiss-cpu` or `hnswlib`
- Move the matcher inference to a dedicated service (Azure Function, batch job)
- Push connector + DQ work to Azure Data Factory / Databricks for high-volume ingestion
- The patterns translate directly; only the runtime substrate changes

## Q: How does this differ from open-source MDM tools (AtroCore, Fuyuko, Redpoint)?

**A:** Those are **products** — packaged software you install. DAMIQ is a **blueprint** — patterns + working code you adapt to your stack. Different intent. You'd use AtroCore as a finished system; you'd use DAMIQ to build the right system for your environment, drawing on its working code as scaffolding.

## Q: What about Informatica IDMC, Reltio, Stibo, Profisee?

**A:** Those are commercial MDM platforms; DAMIQ doesn't compete with them. DAMIQ is the *reference architecture* you'd defend in front of a buying committee — and if you're building, the implementation. Phase 4 of the roadmap includes vendor adapters so DAMIQ can sit alongside or in front of those platforms.
