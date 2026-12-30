# ADR 0001 — Escopo de respostas

Nível: solução

## Contexto

INC-01 e INC-02: o mesmo texto identifica políticas diferentes e saldos privados.

## Opções consideradas

Chave global; chave por pessoa com TTL; separar políticas e consultas pessoais.

## Decisão

Incluir a empresa na chave exata e no filtro vetorial antes do LIMIT. Classificar a pergunta antes da leitura e não ler nem gravar nos dois caches se for pessoal.

## Consequências

Políticas continuam compartilháveis. Consultas pessoais custam uma chamada adicional, mas o saldo não depende do TTL. A classificação herdada por palavras-chave limita a cobertura.

## Evidência

`empresa-exato`, `empresa-semantico`, `compartilha-exato`, `compartilha-semantico`, `saldo-atual`: observar origens e 18 → 7 → 5 dias.
