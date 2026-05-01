# Demo — Agent-driven via Claude Code (MCP)

5 minutes. Demonstrates calling DAMIQ from Claude Code using the MCP server.

This same pattern works for Cursor and any Hermes-Nous setup that supports MCP.

## Setup

1. Install the MCP SDK:
   ```bash
   pip install mcp
   ```

2. Add DAMIQ to your Claude Code config at `~/.config/claude/mcp.json`:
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

3. Restart Claude Code. The DAMIQ tools should appear in its tool list.

## Conversation script

Open Claude Code. Try this:

> **You:** What DAMIQ tools are available?

Claude Code will list the `damiq_*` tools.

> **You:** What domains does DAMIQ master?

It calls `damiq_list_domains`. Returns `[asset, counterparty, customer, employee, location, product, vendor]`.

> **You:** Show me the available sample data.

It calls `damiq_list_sample_data`. Returns the 15 CSV filenames.

> **You:** Profile shared/sample_data/asset__helix_cmms.csv.

It calls `damiq_vesta_profile` and surfaces the column-level statistics.

> **You:** What columns in shared/sample_data/asset__brightline_scada.csv map to the asset canonical model?

It calls `damiq_hermes_map_schema` with the CSV path. Returns the proposal with confidence scores.

> **You:** Run end-to-end mastering on the asset demo and tell me how many golden records there are.

It calls `damiq_run_full_pipeline`. The result includes counts and the golden records themselves.

> **You:** Are there any records in the review queue? If so, summarize them.

It looks at the previous result's `review_queue` and gives you a plain-English summary of the borderline match decisions.

## What this demonstrates

You just used a natural-language conversation to:
- Explore the DAMIQ surface
- Profile a source
- Get an AI-proposed schema mapping
- Run end-to-end mastering
- Inspect the review queue

No code written. No CLI commands memorized. Same DAMIQ — different interface.

This is what makes DAMIQ MCP-ready: every Pantheon stage is a tool, callable from any agentic AI runtime.
