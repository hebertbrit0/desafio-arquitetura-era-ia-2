# 0005. Exportar traces pelo Collector, capturar conteúdo por ambiente e redigir PII

- Status: aceita
- Data: 2026-12-29
- Nível: corporativa

## Contexto

O INC-06 achou CPF e salário nos traces do Jaeger de produção. A aplicação exportava direto para o Jaeger e gravava pergunta, prompt e resposta em todo ambiente. O bloco do colaborador inclui CPF e salário. O suporte precisa ver o que o modelo recebeu para investigar; o DPO precisa que dado pessoal não fique espalhado. Um único span `ask` também não mostrava se a falha estava no cache, na busca ou na chamada.

## Opções consideradas

1. Continuar exportando direto ao Jaeger e só omitir CPF no código da aplicação.
2. Desligar telemetria de conteúdo em qualquer ambiente.
3. A aplicação exporta só para o OpenTelemetry Collector; a captura de conteúdo depende de `APP_ENV`; o Collector redige CPF e salário antes do Jaeger.

## Decisão

A opção 3. O destino do trace é uma escolha reversível; a instrumentação e a redação ficam no Collector, serviço `otel-collector`, configuração em `otel/config.yaml`. Em `production` nenhum conteúdo de pergunta, mensagem ou resposta entra no span. Em `development` as mensagens system e user enviadas ao modelo entram, inclusive a data e a hora. Em qualquer ambiente o Collector substitui CPF (`\d{3}.\d{3}.\d{3}-\d{2}`) e os salários do `hr-fake` antes de exportar ao Jaeger. O trace de `/ask` ganha spans `cache.lookup`, `retrieval.search` e `llm.chat`, com os atributos GenAI de modelo e uso de tokens.

A redação no Collector protege inclusive o que a aplicação capturar por engano. A decisão de não capturar conteúdo em produção fica na aplicação.

## Consequências

O Jaeger deixa de ser o destino direto da aplicação. Investigação de prompt exige subir em `development`. CPF e salário não aparecem na API do Jaeger mesmo quando o prompt é capturado. Um Collector mal configurado impede a subida com `--wait`; o motivo fica em `docker compose logs otel-collector`.

## Evidência

Itens `inc06-pii-fora-do-jaeger`, `inc06-spans-por-etapa` e `inc06-production-sem-conteudo`. Em `development`, o trace de uma pergunta pessoal mostra as mensagens com `Data e hora atual:` e com CPF e salário já redigidos.
