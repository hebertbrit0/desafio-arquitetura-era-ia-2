# INC-04: custo de IA sobe sem erro

## Reprodução

```
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }

curl -s -X POST localhost:8090/admin/reset
ask tok-daniela "Qual a operadora do plano de saúde?"
ask tok-daniela "As férias coletivas são descontadas do saldo?"
curl -s "localhost:8090/admin/calls?last=10"
```

## Observado

- As duas perguntas chegaram ao modelo (`origin: model`).
- As duas chamadas `answer` em `/admin/calls` tiveram `cached_tokens: 0`, com cerca de 1.650 tokens de entrada cada.
- O `MANUAL` em `app/assistant/prompt.py` tem 5.759 caracteres, cerca de 1.440 tokens, acima do mínimo de 1.024 do prompt cache do provider.
- O `app/CHANGELOG.md` registra em 2026-08-12 que a data e a hora passaram a ir no início das instruções. O INC-04 aponta o salto de custo a partir de 12/08, com volume de chamadas estável.

## Causa

O prompt cache do provider é match de prefixo. Qualquer caractere diferente no começo zera o aproveitamento. Em `app/assistant/prompt.py` a data e a hora entram antes do texto estável:

```python
def system_prompt() -> str:
    now = datetime.now(BRT).isoformat()
    return f"Data e hora atual: {now}\n\n{MANUAL}"
```

Cada chamada começa com um timestamp diferente, então o prefixo comum fica abaixo de 1.024 tokens e `cached_tokens` permanece 0. A feature de 12/08 continua necessária; o defeito é a posição do timestamp.

## Correção

- ADR: [0003. Manter o prefixo do system prompt estável para o cache do provider](../adr/0003-prefixo-do-prompt.md)
- Itens da suíte: `inc04-prompt-cache-prefixo`
