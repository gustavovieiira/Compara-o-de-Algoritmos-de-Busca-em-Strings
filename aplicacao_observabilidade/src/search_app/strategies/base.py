from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any


class SearchStrategy(ABC):
    name: str
    theoretical_complexity: str
    description: str

    def prepare(self, data: Sequence[str]) -> Any:
        return data

    @abstractmethod
    def search(self, prepared_data: Any, target: str) -> tuple[int | None, int]:
        """Return the original index and number of comparisons."""

