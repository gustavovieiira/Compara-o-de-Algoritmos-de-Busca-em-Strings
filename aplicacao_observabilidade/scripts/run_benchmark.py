from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from search_app.dashboard import write_dashboard
from search_app.datasets import load_values
from search_app.observability import configure_observability
from search_app.sample_data import generate_dataset
from search_app.service import SearchService
from search_app.strategies import DEFAULT_STRATEGIES


def main() -> None:
    parser = argparse.ArgumentParser(description="Executa benchmarks instrumentados por algoritmo.")
    parser.add_argument("--input", default="data/generated/search_dataset.csv")
    parser.add_argument("--column", default="value")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--targets", nargs="*", default=None)
    parser.add_argument("--iterations", type=int, default=3)
    parser.add_argument("--algorithms", nargs="*", default=["linear", "binary", "hash"])
    parser.add_argument("--monitoring-dir", default="monitoring")
    parser.add_argument("--generate-size", type=int, default=50_000)
    parser.add_argument("--generate-dashboard", action="store_true")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Dataset not found. Generating {args.generate_size} rows at {input_path}...")
        generate_dataset(input_path, size=args.generate_size)

    data = load_values(input_path, column=args.column, limit=args.limit)
    if not data:
        raise SystemExit("Dataset is empty.")

    targets = args.targets or _default_targets(data)
    selected_strategies = _select_strategies(args.algorithms)

    observability = configure_observability(args.monitoring_dir)
    service = SearchService(observability)

    print(f"Dataset: {input_path} ({len(data)} rows)")
    print(f"OpenTelemetry enabled: {observability.enabled}")
    print()
    print(f"{'algorithm':<10} {'target':<36} {'found':<7} {'index':<8} {'elapsed_ms':>12} {'comparisons':>12}")

    try:
        for _iteration in range(args.iterations):
            for strategy in selected_strategies:
                for target in targets:
                    result = service.execute(strategy, data, target, dataset_name=input_path.name)
                    index = "" if result.index is None else str(result.index)
                    print(
                        f"{result.algorithm:<10} "
                        f"{result.target[:35]:<36} "
                        f"{str(result.found):<7} "
                        f"{index:<8} "
                        f"{result.elapsed_ms:>12.5f} "
                        f"{result.comparisons:>12}"
                    )
    finally:
        observability.shutdown()

    if args.generate_dashboard:
        dashboard_path = write_dashboard(
            metrics_path=Path(args.monitoring_dir) / "metrics" / "search_runs.jsonl",
            output_path=Path(args.monitoring_dir) / "dashboard.html",
        )
        print()
        print(f"Dashboard generated: {dashboard_path}")


def _default_targets(data: list[str]) -> list[str]:
    return [
        data[0],
        data[len(data) // 2],
        data[-1],
        "cliente-999999-nao-encontrado",
    ]


def _select_strategies(names: list[str]):
    selected = []
    for name in names:
        if name not in DEFAULT_STRATEGIES:
            available = ", ".join(sorted(DEFAULT_STRATEGIES))
            raise SystemExit(f"Unknown algorithm '{name}'. Available: {available}")
        selected.append(DEFAULT_STRATEGIES[name])
    return selected


if __name__ == "__main__":
    main()

