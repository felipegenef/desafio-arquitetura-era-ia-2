# INC-01 — Benefício de outra empresa

## Reprodução na v1-baseline

No ambiente descartável da tag, com `.env` preparado e portas livres:

```bash
docker compose down -v
docker compose up -d --build --wait
python3 evals/run.py --incident INC-01
```

## Evidência e itens da suíte

Na [execução completa](../../evals/baselines/v1-baseline.json), após o golden (o primeiro acesso isolado pode vir do modelo):

- `empresa-semantico`: Boreal recebeu R$ 35,00 ou fonte da Estrela via semantic_cache.
- `empresa-exato`: Boreal recebeu R$ 35,00 ou fonte da Estrela via exact_cache.

## Causa na versão recebida

`app/assistant/cache.py`: `exact_key` resume só `normalize(question)`; `get_semantic` ordena toda a tabela por distância sem WHERE. Ambos retornam antes de `retrieval.search`.

Decisão: [ADR 0001](../adr/0001-cache.md).
