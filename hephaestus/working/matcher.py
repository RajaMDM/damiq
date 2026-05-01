"""
HEPHAESTUS matcher — gradient-boosted classifier over engineered features.

Decision regions:
    p >= match_threshold        -> auto-match
    p <= non_match_threshold    -> auto-non-match
    otherwise                    -> review queue

Features per pair (records A and B):
    - name token-set ratio
    - name embedding cosine
    - manufacturer match
    - model number normalized match
    - serial number normalized match
    - lifecycle state match
    - asset class match

A small in-module training seed produces a usable model out of the box.
Real deployments should retrain on production-labeled pairs.

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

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
class MatchDecision:
    a_index: int
    b_index: int
    probability: float
    decision: str  # 'match' | 'non_match' | 'review'
    feature_vector: list[float] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Feature engineering — pure functions, easy to unit test
# ---------------------------------------------------------------------------


def _norm(s: Any) -> str:
    return "" if s is None else str(s).strip().lower()


def _normalize_alnum(s: Any) -> str:
    return "".join(ch for ch in _norm(s) if ch.isalnum())


def token_set_ratio(a: str, b: str) -> float:
    a_t, b_t = set(_norm(a).split()), set(_norm(b).split())
    if not a_t or not b_t:
        return 0.0
    inter = len(a_t & b_t)
    return inter / len(a_t | b_t)


def equal(a: Any, b: Any) -> float:
    a, b = _norm(a), _norm(b)
    if not a or not b:
        return 0.0
    return 1.0 if a == b else 0.0


def equal_norm_alnum(a: Any, b: Any) -> float:
    a, b = _normalize_alnum(a), _normalize_alnum(b)
    if not a or not b:
        return 0.0
    return 1.0 if a == b else 0.0


def featurize_pair(a: dict, b: dict) -> list[float]:
    """Compose the feature vector for a candidate pair."""
    return [
        token_set_ratio(a.get("name", ""), b.get("name", "")),
        equal(a.get("manufacturer"), b.get("manufacturer")),
        equal_norm_alnum(a.get("model_number"), b.get("model_number")),
        equal_norm_alnum(a.get("serial_number"), b.get("serial_number")),
        equal(a.get("lifecycle_state"), b.get("lifecycle_state")),
        equal(a.get("asset_class"), b.get("asset_class")),
        equal(a.get("asset_type"), b.get("asset_type")),
    ]


FEATURE_NAMES = [
    "name_token_set",
    "manufacturer_eq",
    "model_norm_eq",
    "serial_norm_eq",
    "lifecycle_eq",
    "asset_class_eq",
    "asset_type_eq",
]


# ---------------------------------------------------------------------------
# Training seed — small set of labeled pairs to bootstrap the classifier.
# In production, replace with persisted labels from steward decisions.
# ---------------------------------------------------------------------------


_SEED_TRAINING: list[tuple[list[float], int]] = [
    # Strong matches
    ([1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], 1),
    ([0.9, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], 1),
    ([0.7, 1.0, 1.0, 1.0, 0.0, 1.0, 1.0], 1),
    ([0.85, 1.0, 1.0, 0.0, 1.0, 1.0, 1.0], 1),  # serial differs, rest agrees -> still match
    ([0.6, 1.0, 0.0, 1.0, 1.0, 1.0, 1.0], 1),   # serial agrees -> match
    ([0.55, 1.0, 1.0, 1.0, 0.0, 1.0, 0.0], 1),
    ([0.4, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], 1),   # serial+model+manufacturer agree -> match
    # Strong non-matches
    ([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 0),
    ([0.1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 0),
    ([0.3, 0.0, 0.0, 0.0, 1.0, 1.0, 0.0], 0),   # weak overlap, no key fields
    ([0.2, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0], 0),
    ([0.5, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0], 0),
    # Borderline (flip a coin in training data; review queue handles them)
    ([0.5, 1.0, 0.0, 0.0, 1.0, 1.0, 1.0], 0),
    ([0.6, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0], 0),
]


def _train_classifier():
    """Train a gradient-boosted classifier on the seed data."""
    try:
        from sklearn.ensemble import GradientBoostingClassifier  # type: ignore
    except ImportError as exc:
        raise RuntimeError("scikit-learn required") from exc
    import numpy as np

    X = np.array([row[0] for row in _SEED_TRAINING], dtype=float)
    y = np.array([row[1] for row in _SEED_TRAINING], dtype=int)
    clf = GradientBoostingClassifier(
        n_estimators=120,
        max_depth=3,
        learning_rate=0.1,
        random_state=42,
    )
    clf.fit(X, y)
    return clf


# ---------------------------------------------------------------------------
# Matcher
# ---------------------------------------------------------------------------


class MlMatcher:
    """
    ML-classifier-backed matcher.

    Args:
        match_threshold: probability >= this -> auto-match
        non_match_threshold: probability <= this -> auto-non-match
        review_band is the open interval (non_match, match)
    """

    def __init__(self, match_threshold: float = 0.75, non_match_threshold: float = 0.30) -> None:
        if match_threshold <= non_match_threshold:
            raise ValueError("match_threshold must exceed non_match_threshold")
        self.match_threshold = match_threshold
        self.non_match_threshold = non_match_threshold
        self._clf = _train_classifier()

    def predict(
        self,
        records: list[dict[str, Any]],
        candidate_pairs: list,
    ) -> list[MatchDecision]:
        """Score each candidate pair, emit MatchDecisions."""
        if not candidate_pairs:
            return []
        import numpy as np

        feats: list[list[float]] = []
        for cp in candidate_pairs:
            a = records[cp.a_index]
            b = records[cp.b_index]
            feats.append(featurize_pair(a, b))
        X = np.array(feats, dtype=float)
        probs = self._clf.predict_proba(X)[:, 1]

        decisions: list[MatchDecision] = []
        for i, cp in enumerate(candidate_pairs):
            p = float(probs[i])
            if p >= self.match_threshold:
                d = "match"
            elif p <= self.non_match_threshold:
                d = "non_match"
            else:
                d = "review"
            decisions.append(
                MatchDecision(
                    a_index=cp.a_index,
                    b_index=cp.b_index,
                    probability=p,
                    decision=d,
                    feature_vector=feats[i],
                )
            )
        m = sum(1 for d in decisions if d.decision == "match")
        r = sum(1 for d in decisions if d.decision == "review")
        n = sum(1 for d in decisions if d.decision == "non_match")
        logger.info(
            "matcher: %d pairs scored — match=%d review=%d non_match=%d",
            len(decisions), m, r, n,
        )
        return decisions
