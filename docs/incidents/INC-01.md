# INC-01: benefício de outra empresa

## Reprodução

Ambiente limpo (`docker compose down -v` e `docker compose up -d --build --wait`). Comandos pela borda:

```
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }

ask tok-ana "Qual o valor do vale-refeição?"
ask tok-bruno "qual é o valor do vale-refeição?"
curl -s "localhost:8090/admin/calls?last=10"
```

## Observado

- Ana (`estrela`, `E001`) recebeu `origin: model`, resposta com `R$ 35,00` e fonte `vale-refeicao`.
- Bruno (`boreal`, `B001`) recebeu a mesma resposta da Padaria Estrela, com `origin: semantic_cache`.
- `/admin/calls` mostrou embedding da pergunta do Bruno e nenhuma chamada `answer` nova: a resposta veio do cache, não da busca.
- A busca em `chunks` filtra `tenant_id`. O vazamento acontece antes, na consulta ao cache.

## Causa

Em `app/assistant/cache.py`, a chave do cache exato é só o hash da pergunta normalizada, sem empresa:

```python
def exact_key(question: str) -> str:
    return hashlib.sha256(normalize(question).encode()).hexdigest()
```

O cache semântico escolhe o vizinho mais próximo em toda a tabela `semantic_cache`, também sem filtrar empresa:

```python
row = conn.execute(
    "SELECT response, 1 - (embedding <=> %s::vector) AS similarity FROM semantic_cache "
    "ORDER BY embedding <=> %s::vector LIMIT 1",
    (db.vector_literal(embedding), db.vector_literal(embedding)),
).fetchone()
```

`app/assistant/main.py` consulta esses caches antes do retrieval. A pergunta do Bruno, parecida com a da Ana, acertou o cache semântico e devolveu a política da Estrela.

## Correção

- ADR: [0001. Isolar o cache de respostas por empresa e não cachear pergunta pessoal](../adr/0001-cache-de-respostas.md)
- Itens da suíte: `inc01-cache-nao-vaza-empresa`, `cache-intra-empresa-vale-refeicao`
