import httpx

from . import config, telemetry

_client = httpx.Client(
    base_url=config.PROVIDER_BASE_URL,
    headers={"Authorization": f"Bearer {config.PROVIDER_API_KEY}"},
    timeout=20.0,
)


def chat(messages: list[dict]) -> tuple[str, dict]:
    """Devolve o texto gerado e o objeto usage do provider."""
    with telemetry.tracer.start_as_current_span("llm.chat") as span:
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", config.CHAT_MODEL)
        if config.CAPTURE_CONTENT:
            span.set_attribute("app.llm.system", messages[0]["content"] if messages else "")
            span.set_attribute("app.llm.user", messages[1]["content"] if len(messages) > 1 else "")
        response = _client.post("/chat/completions", json={"model": config.CHAT_MODEL, "messages": messages})
        response.raise_for_status()
        body = response.json()
        usage = body.get("usage", {})
        details = usage.get("prompt_tokens_details") or {}
        span.set_attribute("gen_ai.usage.input_tokens", int(usage.get("prompt_tokens") or 0))
        span.set_attribute("gen_ai.usage.output_tokens", int(usage.get("completion_tokens") or 0))
        span.set_attribute("gen_ai.usage.cache_read.input_tokens", int(details.get("cached_tokens") or 0))
        return body["choices"][0]["message"]["content"], usage


def embed(texts: list[str]) -> list[list[float]]:
    with telemetry.tracer.start_as_current_span("llm.embed") as span:
        span.set_attribute("gen_ai.operation.name", "embeddings")
        span.set_attribute("gen_ai.request.model", config.EMBEDDING_MODEL)
        response = _client.post("/embeddings", json={"model": config.EMBEDDING_MODEL, "input": texts})
        response.raise_for_status()
        data = sorted(response.json()["data"], key=lambda item: item["index"])
        return [item["embedding"] for item in data]
