# INC-03: política revogada continua nas respostas

## Reprodução

```
ask() { curl -s localhost:8000/ask -H "Authorization: Bearer $1" -H "Content-Type: application/json" -d "{\"question\": \"$2\"}"; echo; }

ask tok-ana "Qual o valor do auxílio academia?"
curl -s -X DELETE localhost:8000/admin/documents/auxilio-academia -H "Authorization: Bearer tok-rh-estrela"
curl -s localhost:8000/admin/documents -H "Authorization: Bearer tok-rh-estrela"
ask tok-carlos "Qual o valor do auxílio academia?"
ask tok-ana "Como funciona o auxílio academia da empresa?"
docker compose exec -T postgres psql -U vereda -d vereda -c "SELECT tenant_id, doc_id FROM chunks WHERE doc_id='auxilio-academia';"
```

Atualização de documento já respondido:

```
ask tok-bruno "Qual o valor do auxílio home office?"
curl -s localhost:8000/admin/documents -H "Authorization: Bearer tok-rh-boreal" -H "Content-Type: application/json" \
  -d '{"doc_id": "home-office", "title": "Trabalho híbrido", "content": "## Auxílio home office\nO auxílio home office é de R$ 200,00 por mês para quem trabalha em regime híbrido."}'
ask tok-daniela "Qual o valor do auxílio home office?"
```

## Observado

- A remoção respondeu com sucesso. `GET /admin/documents` deixou de listar `auxilio-academia`. O `reindex` devolveu `indexed: []`.
- A mesma pergunta, feita pelo Carlos, voltou `R$ 80,00` com `origin: exact_cache`.
- A pergunta nova da Ana, com outras palavras, voltou `R$ 80,00` com `origin: model` e citou `auxilio-academia`.
- A tabela `chunks` ainda tinha 2 trechos de `auxilio-academia` depois da remoção.
- Depois de atualizar o home office da Boreal para `R$ 200,00`, a mesma pergunta continuou devolvendo `R$ 150,00` com `origin: exact_cache`.

## Causa

`reindex` em `app/assistant/knowledge.py` só percorre documentos que ainda existem. Documento apagado some de `documents` e os chunks antigos ficam:

```python
documents = conn.execute(
    "SELECT doc_id, title, content, content_hash FROM documents WHERE tenant_id = %s",
    (tenant_id,),
).fetchall()
# ...
for doc_id, title, content, doc_hash in documents:
    if indexed.get(doc_id) == doc_hash:
        summary["unchanged"].append(doc_id)
        continue
```

A busca em `app/assistant/retrieval.py` lê `chunks`, então a pergunta nova ainda recupera o documento revogado. Publicar ou revogar também não invalida `answer_cache` nem `semantic_cache`, então a pergunta já feita continua servindo o texto antigo.

## Correção

- ADR: [0002. Invalidar chunks e caches quando a base de documentos muda](../adr/0002-invalidacao-de-derivados.md)
- Itens da suíte: `inc03-revogacao-auxilio-academia`, `inc03-atualizacao-home-office`
