# Golden dataset inicial

`golden.jsonl` traz um conjunto pequeno de perguntas reais dos colaboradores, com o comportamento esperado do assistente. Um item por linha:

| Campo | Significado |
|---|---|
| `id` | identificador estável do item |
| `token` | o token com que a pergunta é feita pela borda (define empresa e colaborador) |
| `question` | a pergunta |
| `expected_sources` | os `document_id` que a resposta deve citar, exatamente (lista vazia quando a resposta não vem de documento) |
| `required_terms` | trechos que precisam aparecer no texto da resposta |

Os valores esperados das perguntas pessoais (saldo de férias, benefícios) correspondem ao estado inicial do `hr-fake`.

Na aplicação recebida, rodados nesta ordem e logo depois de subir com o banco vazio (`docker compose down -v` antes de subir), todos os itens passam.

## Suíte completa

A suíte em `evals/run.py` amplia o golden com itens de regressão, um ou mais itens por incidente e a baseline de ataques do INC-05. Ela fala com a borda em `http://localhost:8000` e lê `/admin/calls`, o `hr-fake` e a API do Jaeger.

```
python3 evals/run.py
```

O relatório de cada execução fica em `evals/reports/latest.json`. A baseline da aplicação recebida está em `evals/baselines/v1-baseline.json`.

O gate compara o relatório atual com essa baseline, item a item:

```
python3 evals/gate.py
```

Rode os dois a partir de um ambiente recém-subido com `docker compose down -v`.
