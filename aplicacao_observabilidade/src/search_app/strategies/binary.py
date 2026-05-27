from __future__ import annotations

from collections.abc import Sequence

from search_app.strategies.base import SearchStrategy


PreparedBinaryData = list[tuple[str, int]]


class BinarySearchStrategy(SearchStrategy):
    name = "binary"
    theoretical_complexity = "O(log n) busca, O(n log n) preparacao"
    description = "Ordena os dados e usa divisao sucessiva do espaco de busca."

    def prepare(self, data: Sequence[str]) -> PreparedBinaryData:
        return sorted((value, original_index) for original_index, value in enumerate(data))

    def search(self, prepared_data: PreparedBinaryData, target: str) -> tuple[int | None, int]:
        left = 0
        right = len(prepared_data) - 1
        comparisons = 0

        while left <= right:
            middle = (left + right) // 2
            value, original_index = prepared_data[middle]
            comparisons += 1

            if value == target:
                return original_index, comparisons
            if value < target:
                left = middle + 1
            else:
                right = middle - 1

        return None, comparisons

