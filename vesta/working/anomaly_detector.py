"""
VESTA anomaly detector — Isolation Forest over numeric + encoded categoricals.

Flags records whose feature pattern is unlike the rest of the cohort. Used
in tandem with the deterministic rule engine: rules catch known errors,
anomaly detection catches unknown errors.

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import argparse
import csv
import json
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
class AnomalyHit:
    record_id: str
    score: float          # the lower (more negative), the more anomalous
    is_anomaly: bool
    feature_summary: dict[str, Any] = field(default_factory=dict)


def _load_sklearn():
    try:
        from sklearn.ensemble import IsolationForest  # type: ignore
        from sklearn.preprocessing import LabelEncoder  # type: ignore
        return IsolationForest, LabelEncoder
    except ImportError as exc:
        raise RuntimeError(
            "scikit-learn required. Install: pip install scikit-learn"
        ) from exc


class AnomalyDetector:
    """
    Fit an Isolation Forest over a record set, then score each record.

    Args:
        contamination: Expected proportion of anomalies. Default 0.05.
        random_state: Reproducibility seed.
        feature_columns: Columns to use as features. If None, auto-detect
            (numeric + low-cardinality categorical).
    """

    def __init__(
        self,
        contamination: float = 0.05,
        random_state: int = 42,
        feature_columns: Optional[list[str]] = None,
    ) -> None:
        self.contamination = contamination
        self.random_state = random_state
        self.feature_columns = feature_columns
        self._model = None
        self._encoders: dict[str, Any] = {}

    @staticmethod
    def _auto_select_features(records: list[dict[str, Any]]) -> list[str]:
        """Pick numeric columns + low-cardinality categoricals."""
        if not records:
            return []
        all_columns: list[str] = []
        seen = set()
        for r in records:
            for k in r.keys():
                if k not in seen:
                    all_columns.append(k)
                    seen.add(k)

        chosen: list[str] = []
        for col in all_columns:
            vals = [r.get(col) for r in records if r.get(col) not in (None, "")]
            if not vals:
                continue
            try:
                [float(v) for v in vals]
                chosen.append(col)
                continue
            except (TypeError, ValueError):
                pass
            unique = len({str(v) for v in vals})
            if unique <= max(8, len(records) // 10):
                chosen.append(col)
        return chosen

    def _build_feature_matrix(
        self, records: list[dict[str, Any]], fit: bool = True
    ):
        import numpy as np

        cols = self.feature_columns or self._auto_select_features(records)
        if not cols:
            raise ValueError("no feature columns selected; pass feature_columns explicitly")
        self._feature_columns_used = cols

        rows: list[list[float]] = []
        for r in records:
            row: list[float] = []
            for col in cols:
                val = r.get(col)
                if val in (None, ""):
                    row.append(0.0)
                    continue
                try:
                    row.append(float(val))
                except (TypeError, ValueError):
                    enc = self._encoders.get(col)
                    if enc is None and fit:
                        from sklearn.preprocessing import LabelEncoder  # type: ignore
                        enc = LabelEncoder()
                        all_vals = [str(rec.get(col, "")) for rec in records]
                        enc.fit(all_vals)
                        self._encoders[col] = enc
                    if enc is None:
                        row.append(0.0)
                    else:
                        try:
                            row.append(float(enc.transform([str(val)])[0]))
                        except ValueError:
                            row.append(0.0)
            rows.append(row)
        return np.array(rows, dtype=float)

    def fit_score(
        self,
        records: list[dict[str, Any]],
        record_id_field: str = "id",
    ) -> list[AnomalyHit]:
        """Fit on the given records and return per-record anomaly scores."""
        IsolationForest, _ = _load_sklearn()
        if not records:
            return []
        X = self._build_feature_matrix(records, fit=True)
        self._model = IsolationForest(
            contamination=self.contamination,
            random_state=self.random_state,
            n_estimators=200,
        )
        self._model.fit(X)
        scores = self._model.decision_function(X)
        preds = self._model.predict(X)  # 1 = inlier, -1 = outlier

        hits: list[AnomalyHit] = []
        for i, r in enumerate(records):
            hits.append(
                AnomalyHit(
                    record_id=str(r.get(record_id_field, "")),
                    score=float(scores[i]),
                    is_anomaly=bool(preds[i] == -1),
                    feature_summary={c: r.get(c) for c in self._feature_columns_used},
                )
            )
        anomalies = sum(1 for h in hits if h.is_anomaly)
        logger.info(
            "anomaly detection: %d records, %d flagged (%.1f%%) using features=%s",
            len(records),
            anomalies,
            100.0 * anomalies / max(1, len(records)),
            self._feature_columns_used,
        )
        return hits


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(description="VESTA anomaly detector")
    p.add_argument("--source", required=True, help="Path to source CSV")
    p.add_argument("--id-field", default=None, help="Column to use as record id")
    p.add_argument("--contamination", type=float, default=0.05)
    p.add_argument("--top", type=int, default=10, help="Show top-N anomalies")
    args = p.parse_args(argv)

    records: list[dict[str, Any]] = []
    with Path(args.source).open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(dict(row))

    id_field = args.id_field or (reader.fieldnames[0] if reader.fieldnames else "id")
    detector = AnomalyDetector(contamination=args.contamination)
    hits = detector.fit_score(records, record_id_field=id_field)
    flagged = sorted([h for h in hits if h.is_anomaly], key=lambda h: h.score)
    print(f"\nTop {args.top} anomalies (lower score = more anomalous):\n")
    for h in flagged[: args.top]:
        print(f"  id={h.record_id}  score={h.score:+.4f}  features={json.dumps(h.feature_summary)[:120]}")
    print(f"\nTotal flagged: {len(flagged)} / {len(hits)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
