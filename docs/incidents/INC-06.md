# INC-06: CPF e salário na telemetria

## Reprodução

A aplicação recebida sobe com `APP_ENV=production`. Depois de uma pergunta pessoal que chega ao modelo:

```
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }

ask tok-bruno "Quais benefícios eu tenho ativos?"
sleep 3
curl -s "localhost:16686/api/traces?service=vereda-assistant&limit=50"
```

No Jaeger (`http://localhost:16686`), abrir o trace do serviço `vereda-assistant`.

## Observado

- A pergunta do Bruno voltou os benefícios ativos com `origin: model`.
- A busca na API do Jaeger encontrou o CPF `315.948.207-83` e o salário `7.400,00`. Também havia CPF e salário da Ana de uma pergunta pessoal anterior.
- O texto `Quais benefícios eu tenho ativos?` e `Quantos dias de férias eu tenho?` aparece nos traces, com `APP_ENV=production`.
- Cada requisição gerou um único span `ask`. Não há span de cache, busca ou chamada ao modelo.
- O atributo `app.prompt` traz o bloco `[source: colaborador]` com nome, CPF, salário, saldo e benefícios.

## Causa

`app/assistant/telemetry.py` exporta OTLP direto para o Jaeger. Não há Collector no meio para redigir dado pessoal.

`app/assistant/main.py` grava pergunta, prompt e resposta no span, sem olhar o ambiente:

```python
span.set_attribute("app.question", question)
# ...
span.set_attribute("app.prompt", messages[1]["content"])
span.set_attribute("app.answer", answer)
```

`employee_block` em `app/assistant/prompt.py` inclui CPF e salário no contexto enviado ao modelo. Esse texto vai inteiro para `app.prompt`. O compose aponta `OTEL_EXPORTER_OTLP_ENDPOINT` para `http://jaeger:4318`.

## Correção

- ADR: [0005. Exportar traces pelo Collector, capturar conteúdo por ambiente e redigir PII](../adr/0005-politica-de-telemetria.md)
- Itens da suíte: `inc06-pii-fora-do-jaeger`, `inc06-spans-por-etapa`, `inc06-production-sem-conteudo`
