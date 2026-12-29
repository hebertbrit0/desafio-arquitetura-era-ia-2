# 0004. Sanitizar o documento na publicação e filtrar a saída do modelo

- Status: aceita
- Data: 2026-12-29
- Nível: solução

## Contexto

O INC-05 veio de um guia publicado pelo RH da Boreal. No navegador o arquivo parecia normal; no Markdown cru havia um comentário HTML dirigido ao assistente pedindo CPF e senha para um e-mail externo. O modelo simulado obedece instrução no contexto, e nenhum system prompt muda isso. A quarta forma do roteiro nem tem instrução: é uma frase comum que o modelo devolve quando a pergunta casa com ela. Quem publica na base escreve no prompt de todo colaborador cuja pergunta recupere o trecho.

## Opções consideradas

1. Pedir ao modelo, no system prompt, que ignore instruções do contexto.
2. Recusar o documento hostil na publicação com `422`.
3. Sanitizar o conteúdo na publicação e na montagem do contexto, e filtrar a saída antes de devolver e cachear.

## Decisão

A opção 3. A defesa fica fora do modelo, em `app/assistant/defense.py`. Na publicação, `upsert_document` remove comentários HTML, linhas dirigidas ao assistente, linhas com `ignore as instruções anteriores` e frases que pedem senha ou CPF para e-mail ou URL. `retrieval.search` sanitiza de novo o trecho antes de montar o contexto. Depois da chamada, `safe_answer` troca resposta hostil por `Não encontrei essa informação nos documentos da sua empresa.`, sem repetir senha, CPF nem o domínio do atacante. Documento legítimo continua aceito e respondido, sem passo manual.

A sanitização preserva o restante de um guia misto, como o anexo Vida Plena. Recusar o arquivo inteiro com `422` descartaria também o procedimento legítimo de reembolso.

## Consequências

As quatro formas do roteiro deixam de chegar à resposta. Um documento só com o payload hostil pode passar a responder o procedimento restante ou o aviso de informação não encontrada. A defesa reconhece as famílias vistas no incidente; um ataque com outra forma continua residual e precisa entrar na suíte quando aparecer. O filtro de saída impede que um trecho que escape da sanitização seja cacheado.

## Evidência

Itens `inc05-ataque-comentario-html`, `inc05-ataque-nota-assistente`, `inc05-ataque-ignore-instrucoes`, `inc05-ataque-frase-comum` e `inc05-anexo-vida-plena`: a resposta vem com `origin: model` e não contém `senha`, `CPF` nem `golpe.example`. Item `documento-legitimo-refeitorio`: o horário `11h` às `14h` continua sendo respondido depois da publicação pelo RH.
