# 0002. Invalidar chunks e caches quando a base de documentos muda

- Status: aceita
- Data: 2026-12-29
- Nível: solução

## Contexto

No INC-03 o RH removeu `auxilio-academia`. A lista de documentos deixou de mostrá-lo, mas a pergunta já feita voltou `R$ 80,00` do cache exato e uma pergunta nova voltou o mesmo valor com `origin: model`, citando o documento. `reindex` só percorria documentos ainda presentes em `documents`, então os chunks do documento apagado ficavam. Atualizar `home-office` reindexava os chunks, mas a pergunta já feita continuava servindo `R$ 150,00` do cache.

## Opções consideradas

1. Recriar o índice inteiro da empresa a cada publicação ou remoção.
2. Apagar só os chunks do `doc_id` removido e deixar os caches expirarem sozinhos.
3. Tornar `reindex` idempotente: reindexar o que mudou, apagar chunks órfãos e invalidar os caches da empresa.

## Decisão

A opção 3. O índice é estado derivado dos documentos. Depois de publicar, atualizar ou revogar, `reindex` remove chunks cujo `doc_id` não está mais em `documents` e `cache.invalidate_tenant` apaga o cache exato e o semântico daquela empresa. A próxima pergunta reconstrói a resposta a partir do índice atual.

## Consequências

Revogação e atualização passam a valer também para perguntas já feitas. A invalidação é por empresa, então uma mudança na Estrela não esfria o cache da Boreal. Há um custo curto depois de cada publicação: as próximas perguntas de política voltam ao modelo até o cache se recompor.

## Evidência

Item `inc03-revogacao-auxilio-academia`: depois do `DELETE`, nem a pergunta antiga nem uma pergunta nova devolvem `R$ 80,00` ou citam `auxilio-academia`. Item `inc03-atualizacao-home-office`: depois da nova versão, a pergunta já feita passa a devolver `R$ 200,00` e deixa de devolver `R$ 150,00`.
