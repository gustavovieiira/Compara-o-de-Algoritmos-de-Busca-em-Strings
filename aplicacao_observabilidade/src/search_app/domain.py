from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class SearchResult:
    algorithm: str
    target: str
    found: bool
    index: int | None
    input_size: int
    comparisons: int
    elapsed_ms: float
    preparation_ms: float
    search_ms: float
    dataset: str
    theoretical_complexity: str
    executed_at: str = field(default_factory=utc_now_iso)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

