# 0006. Reprovar o gate por comparação pareada, item a item

- Status: aceita
- Data: 2026-12-29
- Nível: solução

## Contexto

Uma média mínima esconde regressão: um item crítico pode quebrar enquanto a média sobe. A baseline da aplicação recebida está em `evals/baselines/v1-baseline.json`, com os itens de incidente e os ataques falhando. Sem comparação item a item, o número da suíte não diz o que piorou.

## Opções consideradas

1. Aprovar quando a taxa de acerto ficar acima de um limiar.
2. Regenerar a baseline a cada merge na `main`.
3. Comparar cada item com o mesmo id na baseline e reprovar regressão, incidente, ataque ou erro de avaliador.

## Decisão

A opção 3. `python3 evals/gate.py` roda a suíte e compara com a baseline. O gate reprova quando um item que passava falha agora, quando um item de incidente ou um ataque falha agora, ou quando um avaliador não consegue executar. Item novo, sem estado na baseline, precisa passar. A baseline não é regenerada na `main`. Avaliador quebrado nunca conta como aprovado.

## Consequências

A saída lista cada item reprovado, o motivo e o estado na baseline. O GitHub Actions sobe o compose e roda o mesmo comando em push e pull request. Acrescentar item à suíte depois da tag exige que ele passe; não há como escondê-lo atrás da média.

## Evidência

`python3 evals/gate.py` aprova na aplicação corrigida. Contra o `app/` da tag `v1-baseline`, o gate lista os itens de incidente cuja correção está em `app/`. Com o serviço `app` parado, o gate reprova por erro de avaliador.
