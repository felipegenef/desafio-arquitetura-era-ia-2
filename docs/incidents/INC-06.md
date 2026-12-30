# INC-06 — Exposição no Jaeger

## Reprodução na v1-baseline

No ambiente descartável da tag, com `.env` preparado e portas livres:

```bash
docker compose down -v
docker compose up -d --build --wait
python3 evals/run.py --incident INC-06
```

## Evidência e itens da suíte

Na [execução completa](../../evals/baselines/v1-baseline.json), após o golden (o primeiro acesso isolado pode vir do modelo):

- `privacidade`: CPF ou salário exposto no Jaeger.

## Causa na versão recebida

`app/assistant/main.py`, `ask`: `span.set_attribute("app.prompt", messages[1]["content"])` inclui o bloco de `employee_block` com CPF e salário. `telemetry.setup` exporta sem filtro diretamente ao Jaeger. A evidência registra a presença, não os valores.

Decisão: [ADR 0005](../adr/0005-telemetria.md).
