# Relatorio - Engenharia, Observabilidade e Monitoramento

## Objetivo

Esta etapa evolui a aplicacao para alem dos algoritmos isolados. O foco passa a ser qualidade de codigo, organizacao arquitetural, padroes de projeto, observabilidade e analise do comportamento real de execucao.

## Praticas aplicadas

- Separacao de responsabilidades entre dominio, estrategias, servico, leitura de dados, observabilidade e dashboard.
- Padrao Strategy para permitir trocar algoritmos sem alterar o fluxo principal.
- Retorno padronizado com `SearchResult`.
- Codigo reutilizavel e testavel.
- Scripts separados para gerar dados, executar benchmark e montar dashboard.

## Padrao Strategy

Cada algoritmo implementa a mesma interface `SearchStrategy`:

- `LinearSearchStrategy`: busca sequencial, complexidade teorica O(n).
- `BinarySearchStrategy`: busca binaria em estrutura ordenada, complexidade de busca O(log n), com custo pratico de preparacao O(n log n).
- `HashSearchStrategy`: busca por indice hash, complexidade media O(1), com custo pratico de preparacao O(n).

O `SearchService` recebe qualquer estrategia e executa o mesmo fluxo:

1. Preparar os dados quando necessario.
2. Executar a busca.
3. Medir tempo de preparacao, tempo de busca e tempo total.
4. Contar comparacoes.
5. Registrar logs, metricas e traces.
6. Retornar um `SearchResult`.

## Observabilidade

A aplicacao possui tres pilares de observabilidade:

- Traces: cada execucao cria um span `search.execute`, com atributos do algoritmo, dataset, alvo, tamanho da entrada e resultado.
- Metricas: contadores de execucao, histograma de duracao e contador de achados por algoritmo.
- Logs: cada execucao gera um log estruturado em JSON com os dados principais do resultado.

As saidas ficam na pasta `monitoring/`.

## Monitoramento

O dashboard HTML e gerado a partir de `monitoring/metrics/search_runs.jsonl` e mostra:

- Numero total de execucoes.
- Tempo medio por algoritmo.
- Quantidade de execucoes por algoritmo.
- Media de comparacoes.
- Ultimas execucoes.
- Comparacao visual entre algoritmos.

## Analise teorica e pratica

Na teoria, a busca linear tende a crescer proporcionalmente ao tamanho da entrada. A busca binaria faz menos comparacoes, mas exige dados ordenados. A busca por hash tende a ser muito rapida na consulta, mas tambem exige construir um indice.

Na pratica, o custo de preparacao muda a leitura dos resultados:

- Para uma unica busca, a busca linear pode competir bem porque nao tem custo de preparacao.
- Para varias buscas no mesmo conjunto, hash e binaria se tornam mais interessantes.
- O dashboard ajuda a visualizar essa diferenca porque separa tempo de preparacao, busca e total.

## Como reproduzir

```bash
py scripts/generate_dataset.py --size 50000
py scripts/run_benchmark.py --iterations 3 --generate-dashboard
```

Depois abra:

```text
monitoring/dashboard.html
```
