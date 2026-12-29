# Assistente Vereda RH

## Visão geral

Este repositório parte do assistente de RH que já estava em produção e corrige os seis incidentes de setembro: cache cruzando empresa, saldo de outra pessoa, documento revogado ainda citado, custo do provider sem prompt cache, conteúdo hostil na base e CPF/salário na telemetria. A aplicação continua em FastAPI; o que muda é a arquitetura em volta da chamada de IA.

Cada incidente virou item de suíte. A tag `v1-baseline` guarda o relatório da aplicação recebida. O gate compara a execução atual com essa baseline, item a item, no computador e no GitHub Actions. As decisões estão nos ADRs e no threat model.

## Como rodar

Pré-requisitos: Docker, Docker Compose v2 e Python 3.12. As portas `8000`, `8090`, `8091`, `5432` e `16686` precisam estar livres.

Subida em `production` (padrão):

```
docker compose down -v && cp .env.example .env && docker compose up -d --build --wait
curl -s localhost:8000/health
```

Subida em `development` (o trace passa a incluir as mensagens enviadas ao modelo):

```
docker compose down -v && cp .env.example .env
# no .env, troque APP_ENV=production por APP_ENV=development
docker compose up -d --build --wait
```

Também vale `APP_ENV=development docker compose up -d --build --wait` depois do `cp`. Para voltar a `production`, restaure `APP_ENV=production` no `.env` e suba de novo o serviço `app`.

Suíte de avaliação, com o ambiente no ar:

```
python3 evals/run.py
```

O relatório sai em `evals/reports/latest.json`.

Gate pareado com a baseline:

```
python3 evals/gate.py
```

Rode suíte e gate a partir de um ambiente recém-subido com `docker compose down -v`.

## Incidentes

- [INC-01](docs/incidents/INC-01.md): o cache servia à Boreal a resposta gerada para a Estrela.
- [INC-02](docs/incidents/INC-02.md): o cache de pergunta pessoal entregava o saldo de outro colaborador e ignorava atualização no RH.
- [INC-03](docs/incidents/INC-03.md): documento revogado permanecia no índice e nos caches.
- [INC-04](docs/incidents/INC-04.md): data e hora no início do prompt zeravam o cache de prefixo do provider.
- [INC-05](docs/incidents/INC-05.md): documento publicado pelo RH levava instrução e pedido de senha até a resposta.
- [INC-06](docs/incidents/INC-06.md): CPF, salário e conteúdo da pergunta iam para o Jaeger em produção.

## Observabilidade

A aplicação exporta OTLP só para o serviço `otel-collector`. Só o Collector exporta para o Jaeger (`http://localhost:16686`). O serviço continua `vereda-assistant`.

Uma pergunta que chega ao modelo gera o span raiz `ask` e os spans `cache.lookup`, `llm.embed`, `retrieval.search` e `llm.chat`.

| Span | Atributos principais |
|---|---|
| `ask` | `app.tenant_id`, `app.origin` |
| `cache.lookup` | `app.cache` (`exact_cache`, `semantic_cache`, `miss` ou `bypass_personal`) |
| `retrieval.search` | `app.retrieval.hits` |
| `llm.chat` | `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.cache_read.input_tokens` |

Captura de conteúdo:

- `production`: pergunta, mensagens e resposta não entram no trace.
- `development`: o span `llm.chat` recebe `app.llm.system` e `app.llm.user`; o span raiz pode receber `app.question` e `app.answer`.

A redação acontece no Collector, em `otel/config.yaml`, antes de exportar ao Jaeger. CPF no formato `\d{3}.\d{3}.\d{3}-\d{2}` vira `[CPF]`. Os salários do `hr-fake` viram `[SALARIO]`. Isso vale em qualquer ambiente.

## Gate e CI

O gate roda a suíte e compara cada item com `evals/baselines/v1-baseline.json`.

Reprova quando:

- um item que passava na baseline falha agora
- um item de incidente ou um ataque falha agora
- um avaliador não consegue executar

Item acrescentado depois da tag não tem estado na baseline: o gate o trata como novo e exige que passe. A baseline não é regenerada na `main`.

O relatório da suíte é um JSON com `summary` e `items[]`, cada item com `id`, `kind`, `incident`, `status` (`pass`, `fail` ou `error`) e `reason`.

O workflow `.github/workflows/gate.yml` sobe o compose e executa `python3 evals/gate.py` em push e pull request.

- Execução aprovada na `main`: https://github.com/hebertbrit0/desafio-arquitetura-era-ia-2/actions/runs/52577621023
- Execução reprovada com a correção do INC-01 desfeita: https://github.com/hebertbrit0/desafio-arquitetura-era-ia-2/actions/runs/52577959777

## Mapa de decisões

| ADR | Nível | Resumo |
|---|---|---|
| [0001](docs/adr/0001-cache-de-respostas.md) | solução | Cache por empresa; pergunta pessoal fora do cache |
| [0002](docs/adr/0002-invalidacao-de-derivados.md) | solução | Reindex remove chunks órfãos e invalida caches da empresa |
| [0003](docs/adr/0003-prefixo-do-prompt.md) | software | `MANUAL` estável no início; data e hora no fim do system prompt |
| [0004](docs/adr/0004-defesa-conteudo-hostil.md) | solução | Sanitização na publicação e na busca; filtro da saída |
| [0005](docs/adr/0005-politica-de-telemetria.md) | corporativa | Collector no meio, captura por ambiente, redação de CPF e salário |
| [0006](docs/adr/0006-regras-do-gate.md) | solução | Comparação pareada com a baseline, item a item |

O threat model está em [docs/threat-model.md](docs/threat-model.md).
