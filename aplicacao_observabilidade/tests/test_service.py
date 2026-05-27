from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from search_app.observability import configure_observability
from search_app.service import SearchService
from search_app.strategies import LinearSearchStrategy


class SearchServiceTest(unittest.TestCase):
    def test_execute_returns_search_result_and_records_metric(self) -> None:
        output_dir = ROOT / "monitoring" / "test"
        observability = configure_observability(output_dir)
        service = SearchService(observability)

        result = service.execute(
            LinearSearchStrategy(),
            ["a", "b", "c"],
            "b",
            dataset_name="unit-test",
        )
        observability.shutdown()

        self.assertTrue(result.found)
        self.assertEqual(result.index, 1)
        self.assertEqual(result.algorithm, "linear")
        self.assertTrue((output_dir / "metrics" / "search_runs.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
