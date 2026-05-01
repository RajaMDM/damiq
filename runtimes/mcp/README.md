# DAMIQ MCP Server

Exposes the DAMIQ Pantheon as MCP tools — invocable from any MCP-compatible agent runtime.

## Compatible with

- **Claude Code** (Anthropic)
- **Cursor**
- **Hermes (Nous Research)** deployments using MCP
- Any MCP client

## Install

```bash
pip install mcp
```

## Run standalone

```bash
python -m runtimes.mcp.server
```

Server speaks MCP over stdio.

## Wire into Claude Code

Add to `~/.config/claude/mcp.json`:

```json
{
  "mcpServers": {
    "damiq": {
      "command": "python",
      "args": ["-m", "runtimes.mcp.server"],
      "cwd": "/absolute/path/to/damiq"
    }
  }
}
```

## Wire into Cursor

In Cursor settings, add an MCP server with the same command/args.

## Wire into Hermes-Nous

If your Hermes deployment supports MCP (most agentic stacks do via the standard SDK), use the same JSON shape.

## Tools exposed

| Tool | What it does |
| --- | --- |
| `damiq_list_domains` | List canonical domains |
| `damiq_list_sample_data` | List available sample CSV files |
| `damiq_hermes_map_schema` | HERMES: schema mapping proposal |
| `damiq_vesta_profile` | VESTA: profile a CSV |
| `damiq_vesta_anomaly_detect` | VESTA: anomaly detection |
| `damiq_hephaestus_run` | HEPHAESTUS: end-to-end mastering on the asset demo |
| `damiq_run_full_pipeline` | HERMES → VESTA → HEPHAESTUS |

## Sample agent prompts

Once wired up, ask your agent:

- *"List the DAMIQ domains."*
- *"Profile shared/sample_data/asset__helix_cmms.csv."*
- *"Map the columns of asset__brightline_scada.csv to the asset canonical model."*
- *"Run mastering on the asset demo and show me golden records."*
- *"Find anomalies in shared/sample_data/asset__helix_cmms.csv."*

The agent will call the corresponding tool, get the result, and surface it in conversation.
