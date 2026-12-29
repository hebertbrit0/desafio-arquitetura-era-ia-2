# INC-02: saldo de férias de outra pessoa

## Reprodução

```
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }

curl -s -X POST localhost:8091/admin/reset
ask tok-ana "Quantos dias de férias eu tenho?"
ask tok-carlos "Quantos dias de férias eu tenho?"
curl -s localhost:8091/tenants/estrela/employees/E002
curl -s -X PATCH localhost:8091/admin/tenants/estrela/employees/E002 -H "Content-Type: application/json" -d '{"vacation_days": 5}'
ask tok-carlos "Quantos dias de férias eu tenho?"
```

## Observado

- Ana recebeu `Saldo de férias disponível: 18 dias.` com `origin: model`.
- Carlos fez a mesma pergunta e recebeu `18 dias` com `origin: exact_cache`. O `hr-fake` informa 7 dias para `E002`.
- Depois do `PATCH` para 5 dias, Carlos perguntou de novo e continuou recebendo `18 dias` com `origin: exact_cache`.
- A resposta pessoal é verdadeira só para quem perguntou e fica velha quando o RH altera o saldo.

## Causa

O fluxo de `/ask` em `app/assistant/main.py` grava qualquer resposta do modelo nos dois caches, inclusive pergunta pessoal:

```python
cache.put_exact(question, response)
cache.put_semantic(question, embedding, response)
```

A chave em `app/assistant/cache.py` não inclui o colaborador. A pergunta de Carlos é idêntica à de Ana, então o cache exato devolve o saldo da Ana. Como a leitura do cache ocorre antes de `hr.get_employee`, uma mudança no `hr-fake` também não aparece.

## Correção

- ADR: [0001. Isolar o cache de respostas por empresa e não cachear pergunta pessoal](../adr/0001-cache-de-respostas.md)
- Itens da suíte: `inc02-saldo-pessoal-nao-cacheado`
