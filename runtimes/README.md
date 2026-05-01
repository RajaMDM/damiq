# DAMIQ Runtimes

Eight ways to invoke D.A.M.I.M.I.Q. — pick the one that matches your stack.

| Runtime | What it is | Use when |
| --- | --- | --- |
| [`cli/`](cli/) | Click-based command-line interface | Local dev, scripted runs, CI |
| [`api/`](api/) | FastAPI REST service | Service-oriented integration, consumer pull patterns |
| [`mcp/`](mcp/) | MCP (Model Context Protocol) server | **Claude Code, Cursor, Hermes (Nous Research)**, any MCP-compatible agent |
| [`airflow/`](airflow/) | Apache Airflow DAG | Established orchestration shop |
| [`prefect/`](prefect/) | Prefect flow | Modern Python-first orchestration |
| [`dagster/`](dagster/) | Dagster asset graph | Software-defined-asset thinking |
| [`streamlit/`](streamlit/) | Streamlit stewardship UI | Steward workbench, live demos |
| [`docker/`](docker/) | Docker Compose | Self-contained reproducible deployment |

The CLI, API, and MCP server are full implementations today. The orchestrator integrations (Airflow, Prefect, Dagster) and Streamlit UI are Phase 1 scaffolding — implement against your environment.

## Agentic AI invocation (Claude Code, Cursor, Hermes-Nous)

The MCP server in [`mcp/`](mcp/) exposes every Pantheon stage as a callable tool. Add it to your Claude Code or Cursor config:

```json
{
  "mcpServers": {
    "damiq": {
      "command": "python",
      "args": ["-m", "runtimes.mcp.server"],
      "cwd": "/path/to/damiq"
    }
  }
}
```

Then ask your agent:
- *"Profile the asset CSVs and propose DQ rules."* → calls VESTA tools
- *"Run mastering on the asset domain and show me the review queue."* → calls HEPHAESTUS tools
- *"What columns map to what canonical fields for the helix CMMS source?"* → calls HERMES tool
