# Demo — End-to-end on the CLI

3 minutes. Demonstrates HERMES → VESTA → HEPHAESTUS on the Asset domain.

## Setup (once)

```bash
git clone https://github.com/<your-username>/damiq.git
cd damiq
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Step 1 — Generate sample data

```bash
python -m runtimes.cli.damiq sample-data
```

You'll see 15 CSVs written to `shared/sample_data/` — three sources for assets, two each for the other domains.

## Step 2 — Profile a source

```bash
python -m runtimes.cli.damiq vesta --action profile --source shared/sample_data/asset__helix_cmms.csv
```

Output: per-column completeness, cardinality, top values, inferred type.

## Step 3 — Map source to canonical

```bash
python -m runtimes.cli.damiq hermes --source shared/sample_data/asset__brightline_scada.csv --domain asset
```

Output: JSON proposal mapping `tag_id` → `asset_tag`, `device_serial` → `serial_number`, etc., with confidence scores.

## Step 4 — Detect anomalies

```bash
python -m runtimes.cli.damiq vesta --action anomaly --source shared/sample_data/asset__helix_cmms.csv --contamination 0.1
```

Output: top anomalies ranked by isolation score.

## Step 5 — Run end-to-end mastering

```bash
python -m runtimes.cli.damiq run --domain asset
```

Output:
- HERMES ingests three sources, produces ~10 canonical records
- VESTA profiles them
- HEPHAESTUS blocks → matches → clusters → produces golden records
- Sample golden records printed with their source contributors

You should see records like:
```
master_id: asset-MID-abc123  contribs=['helix_cmms:HF-PMP-00412', 'brightline_scada:BL.PUMP.NORTH.012']
    name: Centrifugal Pump Unit 12
    manufacturer: GraingerWorks
    model_number: GW-CP-450
```

That's a successful mastering — the same physical pump from two different source systems became one golden record with both sources cited.
