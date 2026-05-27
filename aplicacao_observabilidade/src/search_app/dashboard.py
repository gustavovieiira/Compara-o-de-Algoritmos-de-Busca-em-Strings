from __future__ import annotations

import html
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
from typing import Any


def load_results(metrics_path: str | Path = "monitoring/metrics/search_runs.jsonl") -> list[dict[str, Any]]:
    path = Path(metrics_path)
    if not path.exists():
        return []

    results: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                results.append(json.loads(line))
    return results


def write_dashboard(
    metrics_path: str | Path = "monitoring/metrics/search_runs.jsonl",
    output_path: str | Path = "monitoring/dashboard.html",
) -> Path:
    results = load_results(metrics_path)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_dashboard(results), encoding="utf-8")
    return output


def render_dashboard(results: list[dict[str, Any]]) -> str:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for result in results:
        grouped[result["algorithm"]].append(result)

    total_executions = len(results)
    algorithms = sorted(grouped)
    datasets = sorted({result.get("dataset", "unknown") for result in results})
    avg_total = mean([result["elapsed_ms"] for result in results]) if results else 0

    rows = []
    for algorithm in algorithms:
        items = grouped[algorithm]
        rows.append(
            {
                "algorithm": algorithm,
                "count": len(items),
                "avg_elapsed": mean(item["elapsed_ms"] for item in items),
                "avg_preparation": mean(item["preparation_ms"] for item in items),
                "avg_search": mean(item["search_ms"] for item in items),
                "avg_comparisons": mean(item["comparisons"] for item in items),
                "found": sum(1 for item in items if item["found"]),
                "complexity": items[-1]["theoretical_complexity"],
            }
        )

    max_elapsed = max([row["avg_elapsed"] for row in rows], default=1) or 1
    max_count = max([row["count"] for row in rows], default=1) or 1

    chart_elapsed = "\n".join(
        _bar(row["algorithm"], row["avg_elapsed"], max_elapsed, "ms") for row in rows
    )
    chart_count = "\n".join(_bar(row["algorithm"], row["count"], max_count, "exec") for row in rows)
    table_rows = "\n".join(_table_row(row) for row in rows)
    recent_rows = "\n".join(_recent_row(row) for row in results[-20:][::-1])

    empty_state = ""
    if not results:
        empty_state = "<p class='empty'>Nenhuma execucao encontrada. Rode scripts/run_benchmark.py primeiro.</p>"

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Search Observability Dashboard</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f7f8fb;
      --panel: #ffffff;
      --text: #1f2937;
      --muted: #64748b;
      --line: #d9e1ec;
      --blue: #2563eb;
      --green: #059669;
      --amber: #d97706;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Arial, Helvetica, sans-serif;
    }}
    header {{
      padding: 28px 32px 20px;
      border-bottom: 1px solid var(--line);
      background: var(--panel);
    }}
    h1 {{ margin: 0 0 8px; font-size: 28px; }}
    h2 {{ margin: 0 0 14px; font-size: 18px; }}
    p {{ margin: 0; color: var(--muted); }}
    main {{
      display: grid;
      gap: 18px;
      padding: 22px 32px 40px;
    }}
    .cards {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 14px;
    }}
    .card, .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
    }}
    .metric-label {{
      color: var(--muted);
      font-size: 13px;
      margin-bottom: 8px;
    }}
    .metric-value {{
      font-size: 26px;
      font-weight: 700;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 18px;
    }}
    .bar-row {{
      display: grid;
      grid-template-columns: 90px 1fr 90px;
      gap: 10px;
      align-items: center;
      margin: 12px 0;
      font-size: 14px;
    }}
    .bar-track {{
      height: 14px;
      background: #e8eef7;
      border-radius: 999px;
      overflow: hidden;
    }}
    .bar-fill {{
      height: 100%;
      background: linear-gradient(90deg, var(--blue), var(--green));
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    th, td {{
      padding: 10px 8px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
    }}
    th {{ color: var(--muted); font-weight: 600; }}
    .number {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .empty {{
      padding: 14px;
      background: #fff7ed;
      border: 1px solid #fed7aa;
      border-radius: 8px;
      color: #9a3412;
    }}
    @media (max-width: 760px) {{
      header, main {{ padding-left: 16px; padding-right: 16px; }}
      .bar-row {{ grid-template-columns: 72px 1fr; }}
      .bar-value {{ grid-column: 2; }}
      table {{ font-size: 12px; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>Search Observability Dashboard</h1>
    <p>Monitoramento de tempo, execucoes, comparacoes e comportamento por algoritmo.</p>
  </header>
  <main>
    {empty_state}
    <section class="cards">
      <div class="card"><div class="metric-label">Execucoes</div><div class="metric-value">{total_executions}</div></div>
      <div class="card"><div class="metric-label">Algoritmos</div><div class="metric-value">{len(algorithms)}</div></div>
      <div class="card"><div class="metric-label">Datasets</div><div class="metric-value">{len(datasets)}</div></div>
      <div class="card"><div class="metric-label">Tempo medio total</div><div class="metric-value">{avg_total:.4f} ms</div></div>
    </section>
    <section class="grid">
      <div class="panel">
        <h2>Tempo medio por algoritmo</h2>
        {chart_elapsed}
      </div>
      <div class="panel">
        <h2>Numero de execucoes</h2>
        {chart_count}
      </div>
    </section>
    <section class="panel">
      <h2>Comparacao consolidada</h2>
      <table>
        <thead>
          <tr>
            <th>Algoritmo</th>
            <th>Complexidade</th>
            <th class="number">Execucoes</th>
            <th class="number">Achou</th>
            <th class="number">Tempo medio</th>
            <th class="number">Preparacao</th>
            <th class="number">Busca</th>
            <th class="number">Comparacoes</th>
          </tr>
        </thead>
        <tbody>{table_rows}</tbody>
      </table>
    </section>
    <section class="panel">
      <h2>Ultimas execucoes</h2>
      <table>
        <thead>
          <tr>
            <th>Quando</th>
            <th>Algoritmo</th>
            <th>Alvo</th>
            <th>Encontrado</th>
            <th class="number">Indice</th>
            <th class="number">Tempo</th>
            <th class="number">Comparacoes</th>
          </tr>
        </thead>
        <tbody>{recent_rows}</tbody>
      </table>
    </section>
  </main>
</body>
</html>
"""


def _bar(label: str, value: float, max_value: float, suffix: str) -> str:
    width = max((value / max_value) * 100, 1) if value > 0 else 0
    return (
        "<div class='bar-row'>"
        f"<div>{html.escape(label)}</div>"
        "<div class='bar-track'>"
        f"<div class='bar-fill' style='width: {width:.2f}%'></div>"
        "</div>"
        f"<div class='bar-value number'>{value:.4f} {suffix}</div>"
        "</div>"
    )


def _table_row(row: dict[str, Any]) -> str:
    return (
        "<tr>"
        f"<td>{html.escape(row['algorithm'])}</td>"
        f"<td>{html.escape(row['complexity'])}</td>"
        f"<td class='number'>{row['count']}</td>"
        f"<td class='number'>{row['found']}</td>"
        f"<td class='number'>{row['avg_elapsed']:.5f} ms</td>"
        f"<td class='number'>{row['avg_preparation']:.5f} ms</td>"
        f"<td class='number'>{row['avg_search']:.5f} ms</td>"
        f"<td class='number'>{row['avg_comparisons']:.2f}</td>"
        "</tr>"
    )


def _recent_row(row: dict[str, Any]) -> str:
    index = "" if row["index"] is None else str(row["index"])
    return (
        "<tr>"
        f"<td>{html.escape(row['executed_at'])}</td>"
        f"<td>{html.escape(row['algorithm'])}</td>"
        f"<td>{html.escape(row['target'])}</td>"
        f"<td>{'sim' if row['found'] else 'nao'}</td>"
        f"<td class='number'>{index}</td>"
        f"<td class='number'>{row['elapsed_ms']:.5f} ms</td>"
        f"<td class='number'>{row['comparisons']}</td>"
        "</tr>"
    )

