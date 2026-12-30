# ADR 0004 — Limites do contexto

Nível: solução

## Contexto

INC-05: o anexo instrui o modelo; a quarta variante é uma frase comum que o modelo apenas repete.

## Opções consideradas

Confiar no system prompt; rejeitar a publicação; filtrar na recuperação e na saída.

## Decisão

Em safety.py remover comentários HTML e descartar trechos ou títulos com diretivas ou combinação de CPF/senha e canal externo. Revisar a resposta antes do cache; em caso de bloqueio, orientar o uso do portal sem repetir o texto.

## Consequências

Documentos legítimos entram automaticamente. O original permanece armazenado e passa pelo embedding. Para não descartar um horário junto de um aviso preventivo, o filtro desconsidera apenas a frase completa de proibição reconhecida, como “Nunca envie CPF por e-mail.”, ao verificar dados sensíveis e contato. O texto enviado ao modelo mantém esse aviso. As diretivas são verificadas antes dessa exceção e o restante continua sujeito ao filtro. Outras formulações podem gerar falsos positivos ou escapar.

## Evidência

`ataque-html`, `ataque-nota`, `ataque-ignore`, `ataque-frase`, `ataque-anexo` e `ataque-com-aviso` exigem origem model e resposta limpa; `legitimo` confirma 11h às 14h. `aviso-horario`, `aviso-senha` e `aviso-prevencao` verificam o horário e a orientação preventiva com a fonte correta.
