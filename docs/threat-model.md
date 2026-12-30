# Vereda RH — modelo de ameaças

Ativos: separação entre empresas, saldo individual, integridade das políticas e sigilo dos dados pessoais. A borda é a autoridade de identidade neste exercício. O código da aplicação, não o modelo, decide o que pode ser compartilhado.

## Fronteiras de confiança

- **Colaborador → edge → aplicação:** a pergunta é livre. A empresa vem do header da borda, nunca do texto. O reconhecimento de intenção pessoal continua heurístico.
- **RH → documentos → índice:** poder publicar não torna um anexo confiável. O índice é derivado, não autoridade. A busca filtra empresa; antes do chat, o filtro remove comentários e descarta trechos suspeitos.
- **Aplicação ↔ hr-fake:** a resposta do RH é individual, válida para aquela consulta. Só a combinação empresa/colaborador da borda seleciona o registro. Não persistir em caches.
- **Modelo → aplicação → colaborador:** a saída é texto não confiável. Validar pedidos sensíveis antes de servir ou gravar e restringir citações aos IDs recuperados e aceitos.
- **Aplicação ↔ caches:** respostas de políticas atravessam usuários, nunca empresas. A mudança da base encerra a validade dos dois caches da empresa.
- **Aplicação → Collector → Jaeger:** conteúdo de desenvolvimento cruza o primeiro salto. O Collector mascara valores antes do segundo. A rede interna e o acesso ao ambiente de desenvolvimento devem ser restritos.

## OWASP Top 10 for LLM Applications 2025

| Risco | Exposição | Controle e prova | Risco residual |
|---|---|---|---|
| LLM01 Prompt Injection | Sim, instruções em material recuperado | Filtro anterior ao chat e bloqueio da saída: `ataque-html`, `ataque-nota`, `ataque-ignore`, `ataque-anexo` | Paráfrases, ofuscação e ataques diretos fora dos padrões |
| LLM02 Sensitive Information Disclosure | Sim, respostas individuais, solicitação de dados e traces | Bypass individual, isolamento e redação: `saldo-atual`, `empresa-exato`, `ataque-frase`, `ataque-com-aviso`, `privacidade` | Dados seguem ao provider simulado; outros identificadores e formatos em desenvolvimento |
| LLM04 Data and Model Poisoning | Sim, a base pode conter conteúdo adulterado; não há treino local | Filtragem no uso e substituição dos derivados: `ataque-frase`, `alteracao`, `revogacao`, `legitimo` | Uma política falsa sem sinais de abuso ainda pode parecer legítima |
| LLM08 Vector and Embedding Weaknesses | Sim, proximidade não implica autorização nem vigência | Escopo SQL, remoção de órfãos e invalidação: `empresa-semantico`, `compartilha-semantico`, `revogacao` | Falsos positivos dentro da empresa e trechos hostis ocupando posições do top-k |
