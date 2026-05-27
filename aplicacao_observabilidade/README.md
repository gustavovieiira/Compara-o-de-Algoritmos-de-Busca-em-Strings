# Search Observability App

Aplicacao em Python para a etapa de engenharia de software, padroes de projeto e observabilidade.

O projeto implementa algoritmos de busca com o padrao Strategy, retorna resultados padronizados com `SearchResult`, registra traces, metricas e logs com OpenTelemetry e gera um dashboard HTML com comparacoes entre algoritmos.

## Estrutura

```text
src/search_app/
  domain.py              # SearchResult
  service.py             # orquestracao das execucoes
  datasets.py            # leitura de CSV/TXT
  observability.py       # logs, traces e metricas
  dashboard.py           # geracao do dashboard HTML
  sample_data.py         # criacao de dataset grande
  strategies/            # Strategy Pattern
scripts/
  generate_dataset.py
  run_benchmark.py
  generate_dashboard.py
tests/
relatorio.md
monitoring/
```

## Como executar

Entre na pasta da aplicacao antes de rodar os comandos:

```bash
cd aplicacao_observabilidade
```

Opcionalmente instale as dependencias de OpenTelemetry:

```bash
py -m pip install -r requirements.txt
```

Gere um arquivo grande de teste:

```bash
py scripts/generate_dataset.py --size 50000
```

Execute os algoritmos e gere telemetria:

```bash
py scripts/run_benchmark.py --iterations 3 --generate-dashboard
```

Abra o dashboard gerado:

```text
monitoring/dashboard.html
```

## Executando com arquivo real

Use qualquer arquivo CSV ou TXT grande. Para CSV, informe a coluna que contem o valor pesquisavel.

```bash
py scripts/run_benchmark.py --input caminho/arquivo.csv --column nome_da_coluna --targets valor1 valor2 --iterations 5 --generate-dashboard
```

## Saidas de observabilidade

- Logs: `monitoring/logs/application.log`
- Metricas da aplicacao: `monitoring/metrics/search_runs.jsonl`
- Metricas OpenTelemetry: `monitoring/metrics/otel_metrics.jsonl`
- Traces OpenTelemetry: `monitoring/traces/traces.jsonl`
- Dashboard: `monitoring/dashboard.html`

Se as bibliotecas OpenTelemetry nao estiverem instaladas, a aplicacao continua executando e grava as metricas proprias em JSONL. Com as dependencias instaladas, traces e metricas OpenTelemetry tambem sao exportados para arquivos.

## Testes

```bash
py -m unittest discover -s tests
```
