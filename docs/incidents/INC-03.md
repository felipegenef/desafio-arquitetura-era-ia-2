# INC-03 — Benefício revogado

## Reprodução na v1-baseline

No ambiente descartável da tag, com `.env` preparado e portas livres:

```bash
docker compose down -v
docker compose up -d --build --wait
python3 evals/run.py --incident INC-03
```

## Evidência e itens da suíte

Na [execução completa](../../evals/baselines/v1-baseline.json), após o golden (o primeiro acesso isolado pode vir do modelo):

- `revogacao`: benefício revogado via ['exact_cache', 'model'].
- `alteracao`: versão incorreta via exact_cache.

## Causa na versão recebida

`app/assistant/knowledge.py`, `reindex`: `for doc_id, title, content, doc_hash in documents` só percorre documentos presentes. O DELETE de chunks fica dentro do laço; não há limpeza de respostas. A pergunta inédita ainda cita o auxílio de R$ 80,00; na edição, o cache mantém R$ 150,00 em vez de R$ 200,00.

Decisão: [ADR 0002](../adr/0002-indice.md).
