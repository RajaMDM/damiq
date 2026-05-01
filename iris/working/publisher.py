"""
IRIS publisher — minimal scaffolding for downstream syndication.

Production implementations will subclass `BasePublisher` for specific channels:
file drop, REST webhook, Kafka topic, database replication, etc. The base
contract is small and audit-friendly.

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import json
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


@dataclass
class PublicationEnvelope:
    """The shape every IRIS publication takes on the wire."""

    event_id: str
    schema_version: str
    domain: str
    master_id: str
    payload: dict[str, Any]
    emitted_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class DeliveryResult:
    consumer: str
    event_id: str
    success: bool
    detail: str = ""


@dataclass
class AudienceContract:
    """Defines what a single consumer receives."""

    consumer: str
    domain: str
    schema_version: str
    fields: list[str]              # subset of canonical fields
    cadence: str                    # 'event' | 'snapshot' | 'hybrid'


class BasePublisher(ABC):
    """Subclass per channel: file, webhook, Kafka, DB replication, etc."""

    def __init__(self, contract: AudienceContract) -> None:
        self.contract = contract

    @abstractmethod
    def deliver(self, envelope: PublicationEnvelope) -> DeliveryResult:
        raise NotImplementedError

    def project(self, master_record: dict[str, Any]) -> dict[str, Any]:
        """Project the canonical record onto the consumer's contracted fields."""
        return {f: master_record.get(f) for f in self.contract.fields}


class FileDropPublisher(BasePublisher):
    """Default scaffolding implementation — drops envelopes as JSON files."""

    def __init__(self, contract: AudienceContract, output_dir: Path) -> None:
        super().__init__(contract)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def deliver(self, envelope: PublicationEnvelope) -> DeliveryResult:
        path = self.output_dir / f"{envelope.event_id}.json"
        path.write_text(json.dumps(envelope.__dict__, indent=2, default=str), encoding="utf-8")
        logger.info("wrote envelope %s for consumer=%s", envelope.event_id, self.contract.consumer)
        return DeliveryResult(
            consumer=self.contract.consumer,
            event_id=envelope.event_id,
            success=True,
            detail=str(path),
        )


def publish_many(
    publisher: BasePublisher,
    master_records: Iterable[tuple[str, dict[str, Any]]],
    schema_version: str = "1.0.0",
) -> list[DeliveryResult]:
    """Project + deliver a batch of master records through the given publisher."""
    results: list[DeliveryResult] = []
    for master_id, record in master_records:
        envelope = PublicationEnvelope(
            event_id=f"evt-{master_id}",
            schema_version=schema_version,
            domain=publisher.contract.domain,
            master_id=master_id,
            payload=publisher.project(record),
        )
        results.append(publisher.deliver(envelope))
    return results
