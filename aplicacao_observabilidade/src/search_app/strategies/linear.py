from __future__ import annotations

from collections.abc import Sequence

from search_app.strategies.base import SearchStrategy


class LinearSearchStrategy(SearchStrategy):
    name = "linear"
    theoretical_complexity = "O(n)"
    description = "Percorre os itens um a um ate encontrar o alvo."

    def search(self, prepared_data: Sequence[str], target: str) -> tuple[int | None, int]:
        comparisons = 0
        for index, value in enumerate(prepared_data):
            comparisons += 1
            if value == target:
                return index, comparisons
        return None, comparisons

