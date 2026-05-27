from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from search_app.strategies import BinarySearchStrategy, HashSearchStrategy, LinearSearchStrategy


class SearchStrategyTest(unittest.TestCase):
    def setUp(self) -> None:
        self.data = ["delta", "alpha", "charlie", "bravo"]

    def test_all_strategies_find_existing_value(self) -> None:
        for strategy in [LinearSearchStrategy(), BinarySearchStrategy(), HashSearchStrategy()]:
            with self.subTest(strategy=strategy.name):
                prepared = strategy.prepare(self.data)
                index, comparisons = strategy.search(prepared, "charlie")

                self.assertEqual(index, 2)
                self.assertGreaterEqual(comparisons, 1)

    def test_all_strategies_return_none_when_missing(self) -> None:
        for strategy in [LinearSearchStrategy(), BinarySearchStrategy(), HashSearchStrategy()]:
            with self.subTest(strategy=strategy.name):
                prepared = strategy.prepare(self.data)
                index, comparisons = strategy.search(prepared, "missing")

                self.assertIsNone(index)
                self.assertGreaterEqual(comparisons, 0)


if __name__ == "__main__":
    unittest.main()

