# AI Builder Recipes for DAMIQ

## 1. Match Prediction (HEPHAESTUS)

Train an **AI Builder Prediction** model on labeled match pairs.

- **Input table:** flatten the candidate pair into a single row with engineered features (token-set ratio, manufacturer match, model match, serial match, etc.)
- **Label column:** `is_match` (0/1)
- **Training data:** seed with steward-approved match decisions (mirror what `hephaestus.working.matcher._SEED_TRAINING` does in Python)
- **Inference:** call from the HEPHAESTUS Power Automate flow per candidate pair

**When to use:** when your shop is committed to no-code; the cost of AI Builder credits is acceptable.

**When not to use:** when you need feature-level explainability, when you need to control the threshold per domain, or when training data volume is high (>10K labels) — Azure ML or Python is better.

## 2. Form Processing (Source Onboarding)

Use **AI Builder Form Processing** to extract fields from PDF or image-based source documents (e.g., scanned vendor onboarding forms). Output feeds HERMES's canonical mapping.

## 3. Category Classification (VESTA)

For nameless or cryptic columns, train an **AI Builder Category Classification** model that predicts the field type (email, phone, postal code, currency, name) from sample values.

## 4. Sentiment / Topic (Counterparty news monitoring)

For Counterparty domain, monitor news mentions and pipe sentiment / topic into a watchlist for steward review (KYC adjacent use case).

## Cost orientation

AI Builder uses a credit system. Rough orientation (validate with Microsoft pricing — changes regularly):
- Prediction: ~1 credit per call after free tier
- Form processing: ~1 credit per page
- Category classification: ~1 credit per call

For a high-volume mastering workload (>1M pairs/day), the Python/Azure ML path is materially cheaper.
