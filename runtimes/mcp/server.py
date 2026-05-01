"""
DAMIQ MCP server — exposes the Pantheon as MCP tools.

Compatible with any MCP client: Claude Code, Cursor, the Anthropic CLI,
Hermes (Nous Research) deployments that use MCP, and other agentic frameworks.

Implements MCP protocol over stdio using the official `mcp` Python SDK.

Install:
    pip install mcp

Run:
    python -m runtimes.mcp.server

Add to your MCP client config (Claude Code example, ~/.config/claude/mcp.json):
    {
      "mcpServers": {
        "damiq": {
          "command": "python",
          "args": ["-m", "runtimes.mcp.server"],
          "cwd": "/absolute/path/to/damiq"
        }
      }
    }

Tools exposed:
    damiq_hermes_map_schema      — propose source-to-canonical schema mapping
    damiq_vesta_profile          — profile a record set
    damiq_vesta_anomaly_detect   — anomaly-detect a record set
    damiq_hephaestus_run         — end-to-end mastering on the asset demo
    damiq_run_full_pipeline      — HERMES → VESTA → HEPHAESTUS in one call
    damiq_list_domains           — list canonical domains
    damiq_list_sample_data       — list available sample data files

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import asyncio
import csv
import json
import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import TextContent, Tool
except ImportError as exc:
    raise RuntimeError(
        "mcp SDK required. Install: pip install mcp"
    ) from exc

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


SAMPLE_DATA_DIR = _REPO_ROOT / "shared" / "sample_data"


# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------


TOOLS: list[Tool] = [
    Tool(
        name="damiq_list_domains",
        description="List canonical domains DAMIQ can master (customer, product, vendor, asset, location, employee, counterparty).",
        inputSchema={"type": "object", "properties": {}, "required": []},
    ),
    Tool(
        name="damiq_list_sample_data",
        description="List the sample CSV files available for testing (asset, customer, etc., from fictitious sources).",
        inputSchema={"type": "object", "properties": {}, "required": []},
    ),
    Tool(
        name="damiq_hermes_map_schema",
        description=(
            "HERMES: propose how source columns map to canonical fields. "
            "Provide a CSV path or explicit columns + sample values."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "domain": {"type": "string", "description": "Canonical domain (e.g. 'asset')"},
                "csv_path": {"type": "string", "description": "Optional path to a source CSV"},
                "source_columns": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Source column names (used if csv_path not provided)",
                },
                "sample_values": {
                    "type": "object",
                    "description": "Optional column->[values] map",
                },
            },
            "required": ["domain"],
        },
    ),
    Tool(
        name="damiq_vesta_profile",
        description="VESTA: profile a CSV — completeness, cardinality, top values, type inference.",
        inputSchema={
            "type": "object",
            "properties": {
                "csv_path": {"type": "string", "description": "Path to a CSV"},
            },
            "required": ["csv_path"],
        },
    ),
    Tool(
        name="damiq_vesta_anomaly_detect",
        description="VESTA: run Isolation Forest anomaly detection on a CSV. Flags suspicious records.",
        inputSchema={
            "type": "object",
            "properties": {
                "csv_path": {"type": "string"},
                "contamination": {"type": "number", "description": "Expected anomaly fraction. Default 0.05."},
            },
            "required": ["csv_path"],
        },
    ),
    Tool(
        name="damiq_hephaestus_run",
        description="HEPHAESTUS: run end-to-end mastering on the wired-up asset demo. Returns golden records + review queue.",
        inputSchema={
            "type": "object",
            "properties": {
                "domain": {"type": "string", "default": "asset"},
            },
            "required": [],
        },
    ),
    Tool(
        name="damiq_run_full_pipeline",
        description="Run HERMES → VESTA → HEPHAESTUS end-to-end on the asset demo.",
        inputSchema={
            "type": "object",
            "properties": {
                "domain": {"type": "string", "default": "asset"},
            },
            "required": [],
        },
    ),
]


# ---------------------------------------------------------------------------
# Tool implementations
# ---------------------------------------------------------------------------


def _read_csv(path: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with Path(path).open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))
    return rows


def _t_list_domains() -> str:
    from shared.domain_model import DOMAIN_REGISTRY  # noqa: E402
    return json.dumps(sorted(DOMAIN_REGISTRY.keys()))


def _t_list_sample_data() -> str:
    files = sorted(p.name for p in SAMPLE_DATA_DIR.glob("*.csv"))
    return json.dumps(files, indent=2)


def _t_hermes_map(args: dict) -> str:
    from hermes.working.semantic_schema_mapper import (  # noqa: E402
        SemanticSchemaMapper,
        map_csv_file,
    )

    domain = args["domain"]
    if "csv_path" in args and args["csv_path"]:
        proposal = map_csv_file(Path(args["csv_path"]), domain=domain)
    else:
        cols = args.get("source_columns") or []
        samples = args.get("sample_values")
        mapper = SemanticSchemaMapper(canonical_domain=domain)
        proposal = mapper.propose_mapping(source_columns=cols, sample_values=samples)
    return json.dumps(proposal.to_dict(), indent=2)


def _t_vesta_profile(args: dict) -> str:
    from vesta.working.profiler import profile_records  # noqa: E402
    rows = _read_csv(args["csv_path"])
    report = profile_records(rows)
    return json.dumps(
        {
            "record_count": report.record_count,
            "columns": [
                {
                    "name": c.name,
                    "completeness": round(c.completeness, 4),
                    "cardinality": c.cardinality,
                    "inferred_type": c.inferred_type,
                    "top_values": c.top_values,
                    "min": c.min_value,
                    "max": c.max_value,
                }
                for c in report.columns
            ],
        },
        indent=2,
        default=str,
    )


def _t_vesta_anomaly(args: dict) -> str:
    from vesta.working.anomaly_detector import AnomalyDetector  # noqa: E402
    rows = _read_csv(args["csv_path"])
    if not rows:
        return "[]"
    id_field = list(rows[0].keys())[0]
    det = AnomalyDetector(contamination=float(args.get("contamination", 0.05)))
    hits = det.fit_score(rows, record_id_field=id_field)
    return json.dumps([h.__dict__ for h in hits], indent=2, default=str)


def _t_hephaestus_run(args: dict) -> str:
    from hermes.working.ingestion_pipeline import run_asset_demo  # noqa: E402
    from hephaestus.working.pipeline import MasteringPipeline  # noqa: E402

    if args.get("domain", "asset") != "asset":
        return json.dumps({"error": "Only 'asset' is pre-wired."})
    canonical_records = run_asset_demo()
    records = [r.canonical for r in canonical_records]
    sources = [r.source_system for r in canonical_records]
    record_ids = [r.source_record_id for r in canonical_records]
    pipeline = MasteringPipeline(domain="asset")
    result = pipeline.run(records, sources=sources, record_ids=record_ids)
    return json.dumps(
        {
            "summary": {
                "input_records": result.input_record_count,
                "candidate_pairs": result.candidate_pair_count,
                "auto_match": result.auto_match_count,
                "review": result.review_count,
                "auto_non_match": result.auto_non_match_count,
                "cluster_count": result.cluster_count,
            },
            "golden_records": [g.to_dict() for g in result.golden_records],
        },
        indent=2,
        default=str,
    )


def _t_run_full_pipeline(args: dict) -> str:
    return _t_hephaestus_run(args)  # asset demo IS the full pipeline


TOOL_HANDLERS = {
    "damiq_list_domains": lambda a: _t_list_domains(),
    "damiq_list_sample_data": lambda a: _t_list_sample_data(),
    "damiq_hermes_map_schema": _t_hermes_map,
    "damiq_vesta_profile": _t_vesta_profile,
    "damiq_vesta_anomaly_detect": _t_vesta_anomaly,
    "damiq_hephaestus_run": _t_hephaestus_run,
    "damiq_run_full_pipeline": _t_run_full_pipeline,
}


# ---------------------------------------------------------------------------
# MCP server wiring
# ---------------------------------------------------------------------------


server = Server("damiq")


@server.list_tools()
async def _list_tools() -> list[Tool]:
    return TOOLS


@server.call_tool()
async def _call_tool(name: str, arguments: dict) -> list[TextContent]:
    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]
    try:
        result = handler(arguments)
        return [TextContent(type="text", text=result)]
    except Exception as exc:
        logger.exception("tool %s failed", name)
        return [TextContent(type="text", text=f"Error: {type(exc).__name__}: {exc}")]


async def _amain() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main() -> int:
    asyncio.run(_amain())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
