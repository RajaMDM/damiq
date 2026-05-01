"""
VESTA LLM-based DQ rule generator.

Calls the Anthropic API (Claude) with a domain description and sample data,
asking for proposed validation rules in structured JSON. Output is reviewed
by the Domain SME / Steward before going live.

This is a **bootstrapping accelerator**, not an authoritative rule writer.
Every rule it proposes must be reviewed.

Requires:
    pip install anthropic
    export ANTHROPIC_API_KEY=sk-ant-...

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


@dataclass
class ProposedRule:
    rule_id: str
    field: str
    severity: str  # 'error' | 'warning' | 'info'
    description: str
    check_type: str  # 'regex' | 'range' | 'required' | 'value_set' | 'custom'
    parameters: dict[str, Any] = field(default_factory=dict)
    rationale: str = ""

    def to_dict(self) -> dict:
        return {
            "rule_id": self.rule_id,
            "field": self.field,
            "severity": self.severity,
            "description": self.description,
            "check_type": self.check_type,
            "parameters": self.parameters,
            "rationale": self.rationale,
        }


SYSTEM_PROMPT = """You are a senior data quality engineer. You write conservative, precise validation rules.

Given a domain description and sample data, propose 5–15 deterministic data-quality rules.

Output strictly as a JSON array of rule objects with this schema:
{
  "rule_id": "snake_case identifier",
  "field": "column name",
  "severity": "error" | "warning" | "info",
  "description": "one-sentence human-readable description",
  "check_type": "regex" | "range" | "required" | "value_set" | "custom",
  "parameters": { ... type-specific parameters ... },
  "rationale": "why this rule matters in plain English"
}

Parameters by check_type:
- regex     : { "pattern": "<regex>" }
- range     : { "min": <number>, "max": <number> }
- required  : { } (no parameters)
- value_set : { "allowed": ["val1", "val2", ...] }
- custom    : { "expression": "<plain-English description for the steward>" }

Be conservative. Prefer 'warning' over 'error' when uncertain. Avoid rules that
would require external lookups.

Output ONLY the JSON array. No prose, no markdown fences."""


def _call_anthropic(domain_description: str, sample_records: list[dict], model: str = "claude-sonnet-4-5") -> str:
    try:
        from anthropic import Anthropic  # type: ignore
    except ImportError as exc:
        raise RuntimeError("anthropic SDK required. Install: pip install anthropic") from exc

    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError("ANTHROPIC_API_KEY environment variable not set")

    client = Anthropic()
    user_msg = (
        f"Domain: {domain_description}\n\n"
        f"Sample records (JSON, {len(sample_records)} rows):\n"
        f"{json.dumps(sample_records, indent=2, default=str)[:6000]}"
    )
    response = client.messages.create(
        model=model,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )
    text_blocks = [b.text for b in response.content if hasattr(b, "text")]
    return "".join(text_blocks)


def propose_rules(
    domain_description: str,
    sample_records: list[dict[str, Any]],
    model: str = "claude-sonnet-4-5",
) -> list[ProposedRule]:
    """
    Ask the LLM to propose DQ rules for the given domain and sample data.

    Returns a list of `ProposedRule` instances. The caller is responsible
    for steward review and conversion to live `Rule` objects in `dq_engine`.
    """
    raw = _call_anthropic(domain_description, sample_records, model=model)
    raw = raw.strip()
    # tolerate fenced output even though we asked for none
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        logger.error("LLM returned non-JSON; raw output:\n%s", raw[:1000])
        raise ValueError("LLM returned non-JSON output") from exc

    rules: list[ProposedRule] = []
    for item in data:
        rules.append(
            ProposedRule(
                rule_id=item.get("rule_id", "unnamed_rule"),
                field=item.get("field", ""),
                severity=item.get("severity", "warning"),
                description=item.get("description", ""),
                check_type=item.get("check_type", "custom"),
                parameters=item.get("parameters", {}),
                rationale=item.get("rationale", ""),
            )
        )
    logger.info("LLM proposed %d DQ rules", len(rules))
    return rules


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(description="VESTA LLM rule generator (Anthropic)")
    p.add_argument("--source", required=True, help="Sample CSV")
    p.add_argument("--domain", required=True, help="Domain name (asset, customer, etc.)")
    p.add_argument(
        "--description",
        default=None,
        help="Optional one-line domain description; defaults to '<domain> records from an enterprise data system'",
    )
    p.add_argument("--samples", type=int, default=20)
    p.add_argument("--model", default="claude-sonnet-4-5")
    p.add_argument("--output", default=None, help="Write proposed rules to JSON")
    args = p.parse_args(argv)

    records: list[dict[str, Any]] = []
    with Path(args.source).open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i >= args.samples:
                break
            records.append(dict(row))

    desc = args.description or f"{args.domain} records from an enterprise data system"
    rules = propose_rules(domain_description=desc, sample_records=records, model=args.model)
    payload = json.dumps([r.to_dict() for r in rules], indent=2)
    if args.output:
        Path(args.output).write_text(payload, encoding="utf-8")
        logger.info("wrote %d proposed rules to %s", len(rules), args.output)
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
