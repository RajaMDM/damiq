"""
VESTA deterministic DQ rule engine.

Three-tier severity: ERROR (blocks downstream), WARNING (annotates),
INFO (logs only). Rule library is composable: each rule is a callable
returning (passed: bool, reason: str | None).

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class RuleViolation:
    record_id: str
    field: str
    rule_id: str
    severity: Severity
    reason: str


@dataclass
class DqResult:
    record_count: int
    violations: list[RuleViolation] = field(default_factory=list)

    @property
    def errors(self) -> list[RuleViolation]:
        return [v for v in self.violations if v.severity == Severity.ERROR]

    @property
    def warnings(self) -> list[RuleViolation]:
        return [v for v in self.violations if v.severity == Severity.WARNING]


@dataclass
class Rule:
    """Atomic DQ rule. `check` returns (passed, reason)."""

    rule_id: str
    field: str
    severity: Severity
    description: str
    check: Callable[[Any, dict[str, Any]], tuple[bool, Optional[str]]]


# ---------------------------------------------------------------------------
# Built-in rule constructors
# ---------------------------------------------------------------------------


def regex_rule(field: str, pattern: str, severity: Severity = Severity.ERROR,
               rule_id: Optional[str] = None) -> Rule:
    """Field value must match the given regex (or be empty)."""
    compiled = re.compile(pattern)
    rid = rule_id or f"regex.{field}"

    def _check(value: Any, _row: dict[str, Any]) -> tuple[bool, Optional[str]]:
        if value in (None, ""):
            return True, None  # completeness is its own rule
        if compiled.fullmatch(str(value)):
            return True, None
        return False, f"value {value!r} does not match {pattern}"

    return Rule(rule_id=rid, field=field, severity=severity,
                description=f"{field} must match {pattern}", check=_check)


def range_rule(field: str, min_: Optional[float] = None, max_: Optional[float] = None,
               severity: Severity = Severity.ERROR, rule_id: Optional[str] = None) -> Rule:
    """Numeric field must lie within [min, max]."""
    rid = rule_id or f"range.{field}"

    def _check(value: Any, _row: dict[str, Any]) -> tuple[bool, Optional[str]]:
        if value in (None, ""):
            return True, None
        try:
            num = float(value)
        except (TypeError, ValueError):
            return False, f"value {value!r} is not numeric"
        if min_ is not None and num < min_:
            return False, f"value {num} below minimum {min_}"
        if max_ is not None and num > max_:
            return False, f"value {num} above maximum {max_}"
        return True, None

    return Rule(rule_id=rid, field=field, severity=severity,
                description=f"{field} ∈ [{min_}, {max_}]", check=_check)


def required_rule(field: str, severity: Severity = Severity.ERROR,
                  rule_id: Optional[str] = None) -> Rule:
    """Field must be non-null and non-empty."""
    rid = rule_id or f"required.{field}"

    def _check(value: Any, _row: dict[str, Any]) -> tuple[bool, Optional[str]]:
        if value in (None, ""):
            return False, "required field is empty"
        return True, None

    return Rule(rule_id=rid, field=field, severity=severity,
                description=f"{field} is required", check=_check)


def value_set_rule(field: str, allowed: set[str], severity: Severity = Severity.ERROR,
                   rule_id: Optional[str] = None) -> Rule:
    """Field value must be in an allowed set (case-insensitive)."""
    rid = rule_id or f"value_set.{field}"
    lower = {s.lower() for s in allowed}

    def _check(value: Any, _row: dict[str, Any]) -> tuple[bool, Optional[str]]:
        if value in (None, ""):
            return True, None
        if str(value).lower() in lower:
            return True, None
        return False, f"value {value!r} not in {allowed}"

    return Rule(rule_id=rid, field=field, severity=severity,
                description=f"{field} ∈ {allowed}", check=_check)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------


class DqEngine:
    """
    Run a list of `Rule`s against a list of records.

    Records can be dicts; the engine reads from `r.get(field)`.
    Each record needs an `id` field for traceability — pass `record_id_field`
    if it's not literally `'id'`.
    """

    def __init__(self, rules: list[Rule], record_id_field: str = "id") -> None:
        self.rules = rules
        self.record_id_field = record_id_field

    def run(self, records: list[dict[str, Any]]) -> DqResult:
        result = DqResult(record_count=len(records))
        for r in records:
            rid = str(r.get(self.record_id_field, ""))
            for rule in self.rules:
                value = r.get(rule.field)
                passed, reason = rule.check(value, r)
                if not passed:
                    result.violations.append(
                        RuleViolation(
                            record_id=rid,
                            field=rule.field,
                            rule_id=rule.rule_id,
                            severity=rule.severity,
                            reason=reason or "rule failed",
                        )
                    )
        logger.info(
            "DQ run: %d records, %d violations (E=%d W=%d)",
            result.record_count,
            len(result.violations),
            len(result.errors),
            len(result.warnings),
        )
        return result
