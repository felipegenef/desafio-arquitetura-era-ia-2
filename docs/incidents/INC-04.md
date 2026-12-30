# INC-04 — Aumento de custo

## Reprodução na v1-baseline

No ambiente descartável da tag, com `.env` preparado e portas livres:

```bash
docker compose down -v
docker compose up -d --build --wait
python3 evals/run.py --incident INC-04
```

## Evidência e itens da suíte

Na [execução completa](../../evals/baselines/v1-baseline.json), após o golden (o primeiro acesso isolado pode vir do modelo):

- `prefixo`: segunda chamada: cached_tokens=0.

## Causa na versão recebida

`app/assistant/prompt.py`, `system_prompt`: desde 12/08 (CHANGELOG), `{now}` precede `{MANUAL}`. A variação quebra a igualdade do prefixo antes dos 1.024 tokens. Consulte também `curl -s localhost:8090/admin/calls` após o teste isolado.

Decisão: [ADR 0003](../adr/0003-prefixo.md).
