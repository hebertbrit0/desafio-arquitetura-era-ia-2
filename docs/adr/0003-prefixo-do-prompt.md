# 0003. Manter o prefixo do system prompt estável para o cache do provider

- Status: aceita
- Data: 2026-12-29
- Nível: software

## Contexto

O INC-04 mostrou o custo diário subir de cerca de US$ 1,59 para US$ 5,43 a partir de 12/08, com o mesmo volume de chamadas e sem erro. Nessa data o CHANGELOG registra que a data e a hora passaram a ir no início das instruções. O prompt cache do provider é match de prefixo: a partir de 1.024 tokens em comum, o prefixo repetido é cobrado a 10%. O `MANUAL` tem 5.759 caracteres, cerca de 1.440 tokens. Com o timestamp na primeira linha, duas chamadas `answer` seguidas tinham `cached_tokens: 0`.

## Opções consideradas

1. Remover data e hora do prompt. Quebra a feature de 12/08.
2. Manter data e hora no início e aceitar o custo.
3. Manter data e hora em toda chamada, no fim do system prompt, depois do `MANUAL` estável.

## Decisão

A opção 3. O modelo continua recebendo a data e a hora atuais. O prefixo comum entre duas chamadas passa a cobrir o `MANUAL` inteiro, acima de 1.024 tokens, e o provider consegue reaproveitar esse prefixo.

## Consequências

Chamadas seguidas ao mesmo modelo voltam a ter `cached_tokens >= 1024`. A feature de prazo continua disponível. Qualquer texto variável colocado de novo no início do system prompt quebra o cache em silêncio; a posição do timestamp passa a ser parte do contrato interno do prompt.

## Evidência

Item `inc04-prompt-cache-prefixo`: duas perguntas seguidas que chegam ao modelo, a segunda chamada `answer` em `/admin/calls` com `cached_tokens >= 1024`. Em `development`, o trace mostra `Data e hora atual:` nas mensagens enviadas ao modelo.
