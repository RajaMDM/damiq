"""
ATLAS reverse-sync — scaffolding for source-side writeback with conflict awareness.

Production implementations subclass `BaseWritebackAdapter` per source system.
The base contract emits `ConflictEvent`s when source-side state has drifted
since the last master read.

Author: Raja Shahnawaz Soni
"""
from __future__ import annotations

import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


@dataclass
class WritebackRequest:
    source_system: str
    source_record_id: str
    master_id: str
    fields_to_write: dict[str, Any]
    expected_source_version: Optional[str] = None
    last_mastered_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class WritebackResult:
    success: bool
    detail: str = ""
    conflict: Optional["ConflictEvent"] = None


@dataclass
class ConflictEvent:
    source_system: str
    source_record_id: str
    master_id: str
    field: str
    master_value: Any
    source_value: Any
    detail: str = ""


class BaseWritebackAdapter(ABC):
    """Per-source-system writeback contract."""

    def __init__(self, source_system: str) -> None:
        self.source_system = source_system

    @abstractmethod
    def get_current_state(self, source_record_id: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def get_current_version(self, source_record_id: str) -> Optional[str]:
        raise NotImplementedError

    @abstractmethod
    def apply_changes(self, source_record_id: str, changes: dict[str, Any]) -> None:
        raise NotImplementedError

    def writeback(self, request: WritebackRequest) -> WritebackResult:
        """Optimistic-concurrency writeback with field-level conflict detection."""
        current_version = self.get_current_version(request.source_record_id)
        if (
            request.expected_source_version is not None
            and current_version is not None
            and current_version != request.expected_source_version
        ):
            current_state = self.get_current_state(request.source_record_id)
            for f, master_v in request.fields_to_write.items():
                source_v = current_state.get(f)
                if source_v is not None and str(source_v) != str(master_v):
                    return WritebackResult(
                        success=False,
                        detail=f"version drift on {self.source_system}/{request.source_record_id}",
                        conflict=ConflictEvent(
                            source_system=self.source_system,
                            source_record_id=request.source_record_id,
                            master_id=request.master_id,
                            field=f,
                            master_value=master_v,
                            source_value=source_v,
                        ),
                    )
        try:
            self.apply_changes(request.source_record_id, request.fields_to_write)
            logger.info(
                "wrote back %d fields to %s/%s",
                len(request.fields_to_write),
                self.source_system,
                request.source_record_id,
            )
            return WritebackResult(success=True, detail="applied")
        except Exception as exc:
            logger.exception("writeback failed for %s/%s", self.source_system, request.source_record_id)
            return WritebackResult(success=False, detail=str(exc))


class InMemoryWritebackAdapter(BaseWritebackAdapter):
    """Reference implementation for tests/demos. Holds an in-memory state map."""

    def __init__(self, source_system: str, initial_state: dict[str, dict[str, Any]]) -> None:
        super().__init__(source_system)
        self._state = dict(initial_state)
        self._versions = {k: "v1" for k in initial_state}

    def get_current_state(self, source_record_id: str) -> dict[str, Any]:
        return dict(self._state.get(source_record_id, {}))

    def get_current_version(self, source_record_id: str) -> Optional[str]:
        return self._versions.get(source_record_id)

    def apply_changes(self, source_record_id: str, changes: dict[str, Any]) -> None:
        rec = self._state.setdefault(source_record_id, {})
        rec.update(changes)
        # bump version
        v = self._versions.get(source_record_id, "v1")
        try:
            n = int(v[1:]) + 1
        except (ValueError, IndexError):
            n = 2
        self._versions[source_record_id] = f"v{n}"
