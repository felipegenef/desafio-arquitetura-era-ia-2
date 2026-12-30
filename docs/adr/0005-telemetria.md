# ADR 0005 — Captura mínima e redação

Nível: solução

## Contexto

INC-06: o suporte precisa das mensagens, mas a telemetria de produção expunha CPF e salário.

## Opções consideradas

Capturar sempre; desligar traces; separar captura na aplicação e redação no Collector.

## Decisão

Somente development inclui system e user. Encaminhar spans via OTLP ao Collector com transformação de todos os atributos textuais de span antes do Jaeger.

## Consequências

O suporte mantém metadados em produção. A máscara de moeda também oculta outros valores com milhar. Não cobre formatos arbitrários, logs nem o trânsito até o Collector.

## Evidência

`privacidade` procura CPF e salários nos traces da execução e verifica etapas e metadados de uma única requisição. `python3 evals/run.py --development` exige mensagens, repete a busca e testa CPF sem pontuação e valores sintéticos sem separador de milhar.
