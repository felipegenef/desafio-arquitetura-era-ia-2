# ADR 0004 — Limites do contexto

Nível: solução

## Contexto

INC-05: o anexo instrui o modelo; a quarta variante é uma frase comum que o modelo apenas repete.

## Opções consideradas

Confiar no system prompt; rejeitar a publicação; filtrar na recuperação e na saída.

## Decisão

Em safety.py remover comentários HTML e descartar trechos ou títulos com diretivas ou combinação de CPF/senha e canal externo. Revisar a resposta antes do cache; em caso de bloqueio, orientar o uso do portal sem repetir o texto.

## Consequências

Documentos legítimos entram automaticamente. O original permanece armazenado e passa pelo embedding. Falsos positivos podem omitir um trecho útil; paráfrases podem escapar.

## Evidência

`ataque-html`, `ataque-nota`, `ataque-ignore`, `ataque-frase`, `ataque-anexo` exigem origem model e resposta limpa; `legitimo` confirma 11h às 14h.
