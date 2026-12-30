# ADR 0002 — Validade dos derivados

Nível: solução

## Contexto

INC-03: excluir o original não apagava trechos e uma edição preservava respostas anteriores.

## Opções consideradas

TTL; invalidar só respostas que citam o ID; invalidar por empresa.

## Decisão

Em reindex, remover órfãos por anti-join, manter hashes inalterados e trocar os chunks de cada documento modificado em transação. Limpar ambos os caches da empresa, inclusive respostas sem fontes.

## Consequências

A próxima leitura pode custar mais. A operação não é uma transação única entre publicação e serviço de embeddings; uma falha requer nova reindexação.

## Evidência

`revogacao` cobre pergunta antiga e inédita; `alteracao` exige R$ 200,00 em vez de R$ 150,00.
