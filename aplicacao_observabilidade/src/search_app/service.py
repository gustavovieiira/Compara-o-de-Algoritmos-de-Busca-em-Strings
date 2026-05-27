from __future__ import annotations

import time
from collections.abc import Sequence

from search_app.domain import SearchResult
from search_app.observability import Observability, configure_observability
from search_app.strategies.base import SearchStrategy


class SearchService:
    def __init__(self, observability: Observability | None = None) -> None:
        self.observability = observability or configure_observability()

    def execute(
        self,
        strategy: SearchStrategy,
        data: Sequence[str],
        target: str,
        dataset_name: str = "unknown",
    ) -> SearchResult:
        attributes = {
            "search.algorithm": strategy.name,
            "search.dataset": dataset_name,
            "search.input_size": len(data),
            "search.target": target,
        }

        with self.observability.tracer.start_as_current_span("search.execute") as span:
            for key, value in attributes.items():
                span.set_attribute(key, value)

            total_start = time.perf_counter()
            try:
                preparation_start = time.perf_counter()
                prepared_data = strategy.prepare(data)
                preparation_ms = (time.perf_counter() - preparation_start) * 1000

                search_start = time.perf_counter()
                index, comparisons = strategy.search(prepared_data, target)
                search_ms = (time.perf_counter() - search_start) * 1000

                elapsed_ms = (time.perf_counter() - total_start) * 1000
                found = index is not None

                span.set_attribute("search.found", found)
                span.set_attribute("search.index", index if index is not None else -1)
                span.set_attribute("search.comparisons", comparisons)
                span.set_attribute("search.elapsed_ms", elapsed_ms)
                span.set_attribute("search.preparation_ms", preparation_ms)
                span.set_attribute("search.search_ms", search_ms)

                result = SearchResult(
                    algorithm=strategy.name,
                    target=target,
                    found=found,
                    index=index,
                    input_size=len(data),
                    comparisons=comparisons,
                    elapsed_ms=round(elapsed_ms, 5),
                    preparation_ms=round(preparation_ms, 5),
                    search_ms=round(search_ms, 5),
                    dataset=dataset_name,
                    theoretical_complexity=strategy.theoretical_complexity,
                    metadata={"strategy_description": strategy.description},
                )
                self.observability.record_result(result)
                return result
            except Exception as exc:
                span.record_exception(exc)
                self.observability.logger.exception("search_execution_failed")
                raise

