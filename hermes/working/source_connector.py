"""
Source connector abstraction for HERMES.

A `BaseConnector` defines the contract every source must implement. The
default `CsvConnector` reads from a CSV file. Real implementations will
extend `BaseConnector` for JDBC, Kafka, S3, REST APIs, etc.

The connector layer is intentionally narrow: it pulls raw records and
yields `SourceRecord` instances. It does not transform, validate, or map —
those are downstream concerns (HERMES's mapping layer, then VESTA's quality
layer).

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import csv
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Iterable, Iterator, Optional

import sys
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.domain_model import SourceRecord  # noqa: E402
from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


class BaseConnector(ABC):
    """
    Contract every HERMES source connector must satisfy.

    A connector knows:
        - which source system it represents (`source_system`)
        - how to extract records as raw payloads (`extract`)
        - how to construct a stable record id (`derive_record_id`)
    """

    def __init__(self, source_system: str) -> None:
        self.source_system = source_system

    @abstractmethod
    def extract(self) -> Iterator[dict]:
        """Yield raw record payloads as dicts."""
        raise NotImplementedError

    @abstractmethod
    def derive_record_id(self, payload: dict) -> str:
        """Return a stable identifier for a given payload."""
        raise NotImplementedError

    def stream(self) -> Iterator[SourceRecord]:
        """
        Wrap `extract()` results into `SourceRecord` envelopes.

        This is the canonical iteration point for downstream HERMES consumers.
        """
        for payload in self.extract():
            yield SourceRecord(
                source_system=self.source_system,
                source_record_id=self.derive_record_id(payload),
                received_at=datetime.utcnow(),
                payload=payload,
            )


class CsvConnector(BaseConnector):
    """
    CSV-backed connector. Default for sample data and lightweight ingestion.

    Args:
        source_system: Logical source name (e.g. 'helix_cmms').
        path: Path to a CSV file with a header row.
        id_columns: Ordered list of column names to use for the record id.
            Their values are concatenated with '|' to form the id.
        encoding: CSV file encoding. Default 'utf-8'.
    """

    def __init__(
        self,
        source_system: str,
        path: Path | str,
        id_columns: Iterable[str],
        encoding: str = "utf-8",
    ) -> None:
        super().__init__(source_system)
        self.path = Path(path)
        self.id_columns = list(id_columns)
        self.encoding = encoding
        if not self.path.exists():
            raise FileNotFoundError(f"CSV not found: {self.path}")

    def extract(self) -> Iterator[dict]:
        with self.path.open(newline="", encoding=self.encoding) as f:
            reader = csv.DictReader(f)
            for row in reader:
                yield dict(row)

    def derive_record_id(self, payload: dict) -> str:
        parts: list[str] = []
        for col in self.id_columns:
            val = payload.get(col)
            if val is None:
                logger.warning(
                    "id column '%s' missing in payload from %s; using ''", col, self.source_system
                )
                val = ""
            parts.append(str(val).strip())
        return "|".join(parts)


# ---------------------------------------------------------------------------
# Connector factory — keep call sites tidy
# ---------------------------------------------------------------------------


def csv_connector(source_system: str, path: Path | str, id_columns: list[str]) -> CsvConnector:
    """Convenience factory for CsvConnector."""
    return CsvConnector(source_system=source_system, path=path, id_columns=id_columns)


# ---------------------------------------------------------------------------
# Future connector skeletons — leave as named stubs so the import surface
# is discoverable even before implementations land.
# ---------------------------------------------------------------------------


class JdbcConnectorStub(BaseConnector):
    """Skeleton — implement against a JDBC-style driver (psycopg2, pyodbc, etc.).

    Not implemented in this blueprint; included so the connector surface is
    discoverable and the pattern is documented.
    """

    def extract(self) -> Iterator[dict]:  # pragma: no cover - stub
        raise NotImplementedError("JDBC connector is a future implementation")

    def derive_record_id(self, payload: dict) -> str:  # pragma: no cover - stub
        raise NotImplementedError


class KafkaConnectorStub(BaseConnector):
    """Skeleton — implement against confluent-kafka-python or aiokafka."""

    def extract(self) -> Iterator[dict]:  # pragma: no cover - stub
        raise NotImplementedError("Kafka connector is a future implementation")

    def derive_record_id(self, payload: dict) -> str:  # pragma: no cover - stub
        raise NotImplementedError
