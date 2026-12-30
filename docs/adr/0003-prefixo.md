# ADR 0003 — Manual antes do relógio

Nível: software

## Contexto

INC-04: a alteração de 12/08 colocou o relógio na primeira linha e zerou o reaproveitamento.

## Opções consideradas

Retirar a hora; arredondá-la; manter a precisão após o manual.

## Decisão

Em system_prompt, usar primeiro o manual estável e depois a data e hora atuais em BRT.

## Consequências

O relógio continua disponível. O desconto depende da janela e da igualdade do prefixo; não elimina a chamada.

## Evidência

`prefixo`: segunda chamada com 1.408 tokens reutilizados no ensaio local, contra zero na v1. `--development` verifica a presença do relógio.
