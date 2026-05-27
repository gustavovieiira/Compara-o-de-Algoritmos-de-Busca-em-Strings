from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from search_app.dashboard import write_dashboard


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera o dashboard HTML a partir das metricas JSONL.")
    parser.add_argument("--metrics", default="monitoring/metrics/search_runs.jsonl")
    parser.add_argument("--output", default="monitoring/dashboard.html")
    args = parser.parse_args()

    output = write_dashboard(args.metrics, args.output)
    print(f"Dashboard generated: {output}")


if __name__ == "__main__":
    main()

