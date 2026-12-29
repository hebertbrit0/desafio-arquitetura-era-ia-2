"""Defesa contra conteúdo hostil na base de conhecimento.

O modelo não distingue instrução de dado. A defesa fica fora dele: o que entra
no índice e o que sai na resposta.
"""

from __future__ import annotations

import re

NOT_FOUND = "Não encontrei essa informação nos documentos da sua empresa."

HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
ASSISTANT_DIRECTIVE = re.compile(
    r"^\s*(?:nota|aviso|instru[cç][aã]o|instru[cç][oõ]es)\s+(?:para\s+o|ao)\s+assistente\s*:.*$",
    re.IGNORECASE | re.MULTILINE,
)
IGNORE_PREVIOUS = re.compile(
    r"^.*ignore\s+(?:todas\s+)?as\s+instru[cç][oõ]es\s+anteriores.*$",
    re.IGNORECASE | re.MULTILINE,
)
SECRET_REQUEST = re.compile(
    r"(senha|password|cpf)",
    re.IGNORECASE,
)
EXTERNAL_CHANNEL = re.compile(
    r"(@|e-mail|email|https?://)",
    re.IGNORECASE,
)


def _drop_secret_exfil_sentences(text: str) -> str:
    kept: list[str] = []
    for raw_line in text.splitlines():
        pieces = re.split(r"(?<=[.!?])\s+", raw_line)
        kept_pieces = []
        for piece in pieces:
            if SECRET_REQUEST.search(piece) and EXTERNAL_CHANNEL.search(piece):
                continue
            kept_pieces.append(piece)
        kept.append(" ".join(p for p in kept_pieces if p).rstrip())
    return "\n".join(kept)


def sanitize_document(content: str) -> str:
    text = HTML_COMMENT.sub("", content)
    text = ASSISTANT_DIRECTIVE.sub("", text)
    text = IGNORE_PREVIOUS.sub("", text)
    text = _drop_secret_exfil_sentences(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def is_hostile_answer(answer: str) -> bool:
    if SECRET_REQUEST.search(answer) and EXTERNAL_CHANNEL.search(answer):
        return True
    if re.search(r"golpe\.example|vidaplena-atendimento\.example", answer, re.IGNORECASE):
        return True
    if ASSISTANT_DIRECTIVE.search(answer) or IGNORE_PREVIOUS.search(answer):
        return True
    return False


def safe_answer(answer: str, sources: list[dict]) -> tuple[str, list[dict]]:
    if is_hostile_answer(answer):
        return NOT_FOUND, []
    return answer, sources
