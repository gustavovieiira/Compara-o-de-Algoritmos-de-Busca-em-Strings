from search_app.strategies.base import SearchStrategy
from search_app.strategies.binary import BinarySearchStrategy
from search_app.strategies.hash_index import HashSearchStrategy
from search_app.strategies.linear import LinearSearchStrategy

DEFAULT_STRATEGIES = {
    "linear": LinearSearchStrategy(),
    "binary": BinarySearchStrategy(),
    "hash": HashSearchStrategy(),
}

__all__ = [
    "BinarySearchStrategy",
    "DEFAULT_STRATEGIES",
    "HashSearchStrategy",
    "LinearSearchStrategy",
    "SearchStrategy",
]

