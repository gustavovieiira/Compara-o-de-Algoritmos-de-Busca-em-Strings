from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from search_app.sample_data import generate_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera um dataset grande para os benchmarks.")
    parser.add_argument("--output", default="data/generated/search_dataset.csv")
    parser.add_argument("--size", type=int, default=50_000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    path = generate_dataset(args.output, size=args.size, seed=args.seed)
    print(f"Dataset generated: {path} ({args.size} rows)")


if __name__ == "__main__":
    main()

