from __future__ import annotations

from collections.abc import Sequence

from search_app.strategies.base import SearchStrategy


PreparedHashData = dict[str, int]


class HashSearchStrategy(SearchStrategy):
    name = "hash"
    theoretical_complexity = "O(1) medio busca, O(n) preparacao"
    description = "Cria um indice em dicionario para consultas diretas."

    def prepare(self, data: Sequence[str]) -> PreparedHashData:
        index: PreparedHashData = {}
        for position, value in enumerate(data):
            index.setdefault(value, position)
        return index

    def search(self, prepared_data: PreparedHashData, target: str) -> tuple[int | None, int]:
        comparisons = 1 if prepared_data else 0
        return prepared_data.get(target), comparisons

