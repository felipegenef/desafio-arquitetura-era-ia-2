# INC-02 — Saldo de outro colaborador

## Reprodução na v1-baseline

No ambiente descartável da tag, com `.env` preparado e portas livres:

```bash
docker compose down -v
docker compose up -d --build --wait
python3 evals/run.py --incident INC-02
```

## Evidência e itens da suíte

Na [execução completa](../../evals/baselines/v1-baseline.json), após o golden (o primeiro acesso isolado pode vir do modelo):

- `saldo-atual`: saldos esperados 18/7/5, obtidos [['18 dias'], ['18 dias'], ['18 dias']], origens=['exact_cache', 'exact_cache', 'exact_cache'].

## Causa na versão recebida

`app/assistant/main.py`, `ask`: `cache.get_exact` e `cache.get_semantic` precedem `hr.is_personal`; os dois `put_*` também gravam respostas individuais. Alterar o RH de 7 para 5 não muda a chave.

Decisão: [ADR 0001](../adr/0001-cache.md).
