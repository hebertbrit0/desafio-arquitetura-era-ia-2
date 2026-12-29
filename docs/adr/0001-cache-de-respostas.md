# 0001. Isolar o cache de respostas por empresa e não cachear pergunta pessoal

- Status: aceita
- Data: 2026-12-29
- Nível: solução

## Contexto

O INC-01 mostrou a Boreal recebendo o vale-refeição da Estrela (`R$ 35,00`) com `origin: semantic_cache`. O INC-02 mostrou Carlos recebendo o saldo da Ana (`18 dias`) com `origin: exact_cache`, e o mesmo cache devolvendo o saldo antigo depois de um `PATCH` no `hr-fake`. A busca em `chunks` já filtrava empresa; o cache era consultado antes e não carregava empresa nem colaborador. A chave exata era só o hash da pergunta. O cache semântico escolhia o vizinho mais próximo na tabela inteira.

## Opções consideradas

1. Desligar os dois caches. Resolve o vazamento e devolve o custo do INC-04.
2. Incluir `tenant_id` e `employee_id` em toda chave, e cachear pergunta pessoal por colaborador.
3. Incluir `tenant_id` na chave e no filtro semântico; não ler nem gravar cache quando a pergunta for pessoal.

## Decisão

A opção 3. A resposta de política depende da empresa, então a chave exata passa a ser `hash(tenant_id + pergunta normalizada)` e o cache semântico filtra `tenant_id`. A resposta pessoal depende do colaborador e do estado atual do `hr-fake`, então ela não entra em nenhum dos dois caches. Política da mesma empresa continua reaproveitável por outro colaborador.

## Consequências

Uma resposta gerada para uma empresa não é servida a outra. Saldo e benefícios sempre consultam o `hr-fake`. O cache continua evitando chamada ao modelo nas perguntas de política repetidas. Pergunta pessoal volta a custar embedding, busca e modelo a cada vez; o volume dessas perguntas é menor que o das políticas.

## Evidência

Item `inc01-cache-nao-vaza-empresa`: Ana pergunta o vale-refeição, Bruno não recebe `R$ 35,00` nem `vale-refeicao`, Carlos recebe a mesma política com `origin` de cache e sem nova chamada `answer`. Item `inc02-saldo-pessoal-nao-cacheado`: Ana vê 18, Carlos vê 7, e depois do `PATCH` Carlos vê 5. Item `cache-intra-empresa-vale-refeicao` protege o reaproveitamento que a v1 já fazia dentro da Estrela.
