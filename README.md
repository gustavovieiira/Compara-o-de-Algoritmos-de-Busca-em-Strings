# Entrega N2 - Estruturas e Observabilidade

Este folder esta organizado em duas partes separadas.

## 1. Repositorio original

Pasta: `repositorio_original/`

Contem o codigo puxado do GitHub da etapa anterior, com os exercicios de:

- arrays
- linked lists
- stacks

Esse material preserva a entrega original focada nos algoritmos.

## 2. Aplicacao evoluida

Pasta: `aplicacao_observabilidade/`

Contem a aplicacao nova/evoluida para a etapa atual, com:

- padrao Strategy
- `SearchResult`
- separacao de responsabilidades
- logs
- metricas
- traces com OpenTelemetry
- dashboard HTML
- benchmark com dataset grande

Para executar a etapa atual:

```bash
cd aplicacao_observabilidade
py scripts/run_benchmark.py --iterations 3 --generate-dashboard
```

Depois abra:

```text
aplicacao_observabilidade/monitoring/dashboard.html
```

