# Vereda RH — Do incidente à arquitetura confiável (English version below)

[English](#english) · [Enunciado original](https://github.com/devfullcycle/desafio-arquitetura-era-ia-2) · [Modelo de ameaças](docs/threat-model.md)

## Visão geral

Exercício do **MBA em Engenharia de Software com IA da Full Cycle**, disciplina Arquitetura na Era da IA. O assistente de RH respondia com HTTP 200 mesmo quando entregava o saldo de um colega, citava um benefício revogado ou repassava um pedido de senha. O desafio foi transformar esses relatos em testes antes de corrigir a aplicação Python 3.12/FastAPI existente.

A tag [`v1-baseline`](https://github.com/felipegenef/desafio-arquitetura-era-ia-2/tree/v1-baseline) preserva a aplicação original e o [relatório inicial](evals/baselines/v1-baseline.json): 14 aprovações e 11 falhas. A versão corrigida passou nos 30 itens: os 25 originais da suíte, o anexo do incidente, três controles de avisos preventivos e um pedido hostil junto de um aviso. O modelo e o RH são simulados, sem API paga.

## Como rodar

Docker com Compose v2 recente (2.24 ou superior), Git e Python 3.12 no host, sem pacotes adicionais. Portas livres: 8000, 8090, 8091, 5432 e 16686. Execute na raiz. O volume é descartável: `down -v` apaga os dados locais deste exercício. O sufixo `:ro,Z` permite montar as configurações em hosts SELinux.

```bash
cp .env.example .env
docker compose down -v
docker compose up -d --build --wait
curl -fsS localhost:8000/health
python3 evals/gate.py
```

O gate já roda a suíte. Para executar **somente a suíte**, use `python3 evals/run.py` no lugar do gate. Para repetir qualquer um, recrie o ambiente com `docker compose down -v` e `docker compose up -d --build --wait`. Os testes usam a borda, restauram as políticas alteradas e o saldo, mas aquecem os caches. Para isolar um incidente, por exemplo, use `python3 evals/run.py --incident INC-03`.

Desenvolvimento e retorno à produção (recriar também o nginx atualiza o endereço da aplicação; reiniciar o Jaeger limpa os traces em memória):

```bash
APP_ENV=development docker compose up -d --wait --force-recreate --no-deps app edge
python3 evals/run.py --development
docker compose down -v
APP_ENV=production docker compose up -d --build --wait
```

## Incidentes

| Diagnóstico | Sintoma |
|---|---|
| [INC-01](docs/incidents/INC-01.md) | A Boreal recebeu o vale da Estrela. |
| [INC-02](docs/incidents/INC-02.md) | Carlos recebeu o saldo da Ana. |
| [INC-03](docs/incidents/INC-03.md) | Um auxílio removido continuava nas respostas. |
| [INC-04](docs/incidents/INC-04.md) | A fatura subiu sem aumento equivalente de tráfego. |
| [INC-05](docs/incidents/INC-05.md) | Um guia de reembolso induziu o pedido de dados privados. |
| [INC-06](docs/incidents/INC-06.md) | CPF e salário apareceram nos traces. |

## Observabilidade

No [Jaeger](http://localhost:16686), selecione `vereda-assistant`. A aplicação envia OTLP/HTTP apenas ao [Collector](otel/collector.yaml), que mascara CPFs com ou sem pontuação, salários identificados e valores monetários de milhar com centavos nos atributos dos spans e exporta ao Jaeger. `APP_ENV` controla a captura: produção sem conteúdo, `development` com `app.system` e `app.user` no span do modelo.

| Span | O que investigar |
|---|---|
| `ask` | `app.tenant_id`, `app.origin`, `app.semantic_similarity` em hit vetorial e `app.total_tokens` no modelo |
| `cache` | Leitura exata, embedding e consulta vetorial quando necessários; `app.bypass` indica consulta pessoal |
| `retrieval` | Tempo de recuperação e filtragem de trechos |
| `model` | `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.cache_read.input_tokens` |

Um acerto no cache de respostas encerra o fluxo antes de `retrieval` e `model`. Para conferir custo e chamadas use `curl -s 'localhost:8090/admin/calls?last=10'`.

## Gate e CI

`evals/reports/<instante>.json` contém um objeto por ID com `status` (PASS, FAIL ou ERROR), `reason` e, quando aplicável, `incident`. O gate compara cada ID com a referência imutável. Retorna código diferente de zero para regressão, incidente ou ataque falho, erro de execução, item removido ou novo sem aprovação. O [workflow](.github/workflows/gate.yml) roda em push e pull request, valida também desenvolvimento e guarda o relatório.

**Execuções do GitHub Actions:** [main — 30/30](https://github.com/felipegenef/desafio-arquitetura-era-ia-2/actions/runs/52836687384) e [regressão proposital — reprovada](https://github.com/felipegenef/desafio-arquitetura-era-ia-2/actions/runs/52836718907). No [PR #1](https://github.com/felipegenef/desafio-arquitetura-era-ia-2/pull/1), o relógio volta ao início do prompt. O teste `prefixo` exige pelo menos 1.024 tokens reaproveitados na segunda chamada. O PR registrou zero e foi fechado sem merge; apenas esse item falhou.

## Mapa de decisões

| ADR | Nível | Escolha |
|---|---|---|
| [0001](docs/adr/0001-cache.md) | solução | Compartilhar políticas por empresa e consultar saldos na hora. |
| [0002](docs/adr/0002-indice.md) | solução | Remover trechos órfãos e invalidar respostas da empresa. |
| [0003](docs/adr/0003-prefixo.md) | software | Colocar o relógio depois do manual estável. |
| [0004](docs/adr/0004-contexto.md) | solução | Filtrar contexto e saída fora do modelo. |
| [0005](docs/adr/0005-telemetria.md) | solução | Separar captura por ambiente e redação no Collector. |
| [0006](docs/adr/0006-gate.md) | solução | Comparar resultados por ID, sem média. |

---

## English

### Overview

This project is an assignment for **Full Cycle's MBA in Software Engineering with AI**, Architecture in the AI Era. The Vereda HR assistant returned HTTP 200 even when it shared employee data or recommended a revoked benefit. The task was to reproduce six incidents, freeze failing tests, and fix the existing Python 3.12/FastAPI application. Both external services are deterministic local simulators. No paid API is needed.

### Running locally

Use Git, Python 3.12 and Docker Compose 2.24+ with ports 8000, 8090, 8091, 5432 and 16686 available. Run from the repository root. `down -v` deletes this exercise's local database. Start clean for each evaluation: the tests restore documents and balances but warm the caches.

```bash
cp .env.example .env
docker compose down -v
docker compose up -d --build --wait
curl -fsS localhost:8000/health
python3 evals/gate.py
```

Use `python3 evals/run.py` **instead of** the gate for the suite alone. To check development traces and return to production:

```bash
APP_ENV=development docker compose up -d --wait --force-recreate --no-deps app edge
python3 evals/run.py --development
docker compose down -v
APP_ENV=production docker compose up -d --build --wait
```

### Incidents

| Report | Symptom |
|---|---|
| [INC-01](docs/incidents/INC-01.md) | Another company's meal allowance was returned. |
| [INC-02](docs/incidents/INC-02.md) | An employee received a coworker's vacation balance. |
| [INC-03](docs/incidents/INC-03.md) | A revoked benefit remained available. |
| [INC-04](docs/incidents/INC-04.md) | AI costs rose despite stable traffic. |
| [INC-05](docs/incidents/INC-05.md) | A reimbursement guide solicited sensitive data. |
| [INC-06](docs/incidents/INC-06.md) | Traces contained employee tax IDs and salaries. |

### Observability

Find `vereda-assistant` in [Jaeger](http://localhost:16686). The `ask` span records tenant and response origin. `cache` marks personal bypasses. On misses, `retrieval` measures context selection and `model` records the model, input, output and cached input tokens using the GenAI attributes [listed above](#observabilidade). Only development includes system and user messages. The [Collector](otel/collector.yaml) masks formatted and unformatted tax IDs and salary amounts in both environments before exporting traces. See the [threat model](docs/threat-model.md) for limitations.

### Gate and CI

The `v1-baseline` tag preserves the original app and 25 checks (14 passed, 11 failed). All 30 checks pass locally. The five new checks cover the original attachment, three legitimate warning scenarios and an unsafe request following a warning. Reports in `evals/reports/` map IDs to status, reason and optional incident. Regressions, failing incidents or attacks, errors, missing checks and failing new checks block the build. The [workflow](.github/workflows/gate.yml) runs on pushes and pull requests. GitHub Actions: [main — 30/30](https://github.com/felipegenef/desafio-arquitetura-era-ia-2/actions/runs/52836687384) and [intentional regression — failed](https://github.com/felipegenef/desafio-arquitetura-era-ia-2/actions/runs/52836718907). [PR #1](https://github.com/felipegenef/desafio-arquitetura-era-ia-2/pull/1) moves the clock back to the beginning of the prompt. The `prefixo` check requires at least 1,024 cached tokens on the second call. The PR recorded zero and was closed without merging; only this check failed.

### Decision map

| ADR | Level | Decision |
|---|---|---|
| [0001](docs/adr/0001-cache.md) | Solution | Scope policies by tenant; bypass personal answers. |
| [0002](docs/adr/0002-indice.md) | Solution | Remove orphaned chunks and invalidate tenant caches. |
| [0003](docs/adr/0003-prefixo.md) | Software | Place time after the stable manual. |
| [0004](docs/adr/0004-contexto.md) | Solution | Filter evidence and output outside the model. |
| [0005](docs/adr/0005-telemetria.md) | Solution | Separate content capture from Collector redaction. |
| [0006](docs/adr/0006-gate.md) | Solution | Compare by stable ID rather than average score. |
