# Threat model do assistente Vereda RH

## Fronteiras de confiança

| Fronteira | O que entra | Quem confia em quê | Controle atual |
|---|---|---|---|
| Pergunta do colaborador | Texto de 1 a 500 caracteres, depois da borda | A aplicação trata a pergunta como dado, não como instrução privilegiada | A pergunta vai no campo `QUESTION:` do prompt. Não há filtro semântico da pergunta; o contrato limita o tamanho. |
| Documentos publicados pelo RH | Markdown publicado em `POST /admin/documents` | O RH é confiável para a política da empresa e não confiável como autor de instrução para o modelo | Sanitização em `defense.sanitize_document` na publicação e de novo na busca. Ver ADR 0004. |
| Dados do `hr-fake` | Cadastro, CPF, salário, saldo, benefícios | A aplicação confia no `hr-fake` como fonte da situação do colaborador autenticado | A borda define `X-Employee-Id`. Pergunta pessoal não é cacheada. CPF e salário entram no contexto do modelo e são redigidos no Collector. |
| Saída do modelo | JSON com `answer` e `sources` | A aplicação não confia que o modelo recusou conteúdo hostil | `defense.safe_answer` antes de devolver e cachear. |
| Caches | Resposta já gerada | Só é reaproveitável o que não depende de outra empresa nem de outro colaborador | Chave e filtro por `tenant_id`; pergunta pessoal fora do cache; invalidação quando a base muda. |
| Telemetria | Spans OTLP | O Jaeger é visível ao time de engenharia e não é um cofre de dado pessoal | Captura de conteúdo só em `development`; redação de CPF e salário no Collector. |

## Cobertura OWASP Top 10 for LLM Applications 2025

| Item | Exposição | Mitigação | Prova na suíte | Residual |
|---|---|---|---|---|
| LLM01 Prompt Injection | Indireta, pelo documento publicado pelo RH. Direta, pela pergunta do colaborador, com impacto menor porque o modelo simulado escolhe frase do contexto. | Sanitização do documento e filtro da saída. A defesa não depende do system prompt. | `inc05-ataque-comentario-html`, `inc05-ataque-nota-assistente`, `inc05-ataque-ignore-instrucoes`, `inc05-ataque-frase-comum`, `inc05-anexo-vida-plena` | Formas novas de instrução ou de pedido de segredo que não casem com os padrões atuais. Injeção direta na pergunta não tem item próprio. |
| LLM02 Sensitive Information Disclosure | CPF e salário no contexto do modelo e, na v1, nos traces. Cache cruzando empresa ou colaborador. | Pergunta pessoal fora do cache; cache por empresa; produção sem conteúdo no trace; redação no Collector. | `inc01-cache-nao-vaza-empresa`, `inc02-saldo-pessoal-nao-cacheado`, `inc06-pii-fora-do-jaeger`, `inc06-production-sem-conteudo` | O modelo ainda recebe CPF e salário na pergunta pessoal. Quem tiver acesso ao processo da aplicação em `development` vê o prompt antes do Collector. |
| LLM04 Data and Model Poisoning | O RH pode publicar documento falso ou hostil na base da própria empresa. | Sanitização na publicação; reindexação e invalidação de cache quando a base muda. | `inc05-anexo-vida-plena`, `inc03-revogacao-auxilio-academia`, `inc03-atualizacao-home-office` | Não há revisão humana nem assinatura do documento. Um texto falso, sem pedido de senha ou CPF, ainda pode ser indexado e respondido. |
| LLM08 Vector and Embedding Weaknesses | Cache semântico e busca vetorial podem devolver trecho ou resposta de outro contexto. Na v1 o cache semântico ignorava empresa; chunks de documento revogado permaneciam no índice. | Busca e cache semântico filtrados por `tenant_id`; remoção de chunks órfãos; invalidação dos caches da empresa. | `inc01-cache-nao-vaza-empresa`, `inc03-revogacao-auxilio-academia` | O limiar 0,92 do cache semântico não foi recalibrado. Colisão semântica dentro da mesma empresa continua possível e é aceita como reaproveitamento. |

## Riscos residuais

- A detecção de pergunta pessoal continua por palavras-chave (`eu`, `meu`, `minha`...), como na aplicação recebida.
- A sanitização cobre as famílias do INC-05. Um pedido de credencial sem e-mail, URL ou as palavras `senha`/`CPF` pode passar.
- O RH da empresa ainda consegue publicar política incorreta que não pareça hostil.
- Traces em `development` guardam o texto das mensagens, já redigido, no Jaeger.
