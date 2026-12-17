"""Вузол контексту: база знань (ЛР 2) передає контекст проєкту агентам (ЛР 3).

Після validate_request вузол kb_context шукає в базі знань фрагменти, що
стосуються екрана (принципи UI, сторінки, ролі, нефункціональні вимоги
проєкту Tasky), і кладе їх у стан сесії:
  kb_context    - текст для інструкції report_writer ({kb_context?});
  kb_citations  - список вікі-посилань [[Нотатка#Розділ]], на які можна посилатися.

Пошук іде через об'єкт з методом query(query, top_k) і атрибутом
max_distance (kb.tools.KnowledgeBase або підмінний пошук у тестах). Якщо
база знань не підключена або недоступна, граф працює далі без контексту.
"""

from __future__ import annotations

import re
from typing import Any, Protocol

from google.adk.agents.context import Context
from google.adk.events.event import Event

KB_QUERY_MAX_CHARS = 400
KB_CONTEXT_TOP_K = 4
KB_FRAGMENT_MAX_CHARS = 700
NO_CONTEXT = "(контекст проєкту з бази знань відсутній)"

_TAG = re.compile(r"<[^>]+>|\{[^{}]*\}")
_CLASSNAMES = re.compile(r'className="[^"]*"')
_SPACES = re.compile(r"\s+")


class ContextRetriever(Protocol):
    max_distance: float

    def query(self, query: str, top_k: int | None = None, tag: str | None = None) -> list[dict]: ...


def build_kb_query(screen: str, hint: str = "") -> str:
    """Запит до бази знань: підказка користувача + видимий текст екрана без розмітки."""
    text = _CLASSNAMES.sub(" ", screen or "")
    text = _TAG.sub(" ", text)
    text = _SPACES.sub(" ", text).strip()
    prefix = "Інтерфейс Tasky, принципи UI, сторінка"
    query = f"{prefix}: {hint.strip()}. {text}" if hint.strip() else f"{prefix}. {text}"
    return query[:KB_QUERY_MAX_CHARS]


def format_kb_context(hits: list[dict]) -> str:
    """Фрагменти як дані (не інструкції) з посиланням на джерело."""
    if not hits:
        return NO_CONTEXT
    parts = []
    for h in hits:
        body = str(h.get("text", ""))[:KB_FRAGMENT_MAX_CHARS].replace("<<<", "").replace(">>>", "")
        parts.append(f"- джерело {h['citation']}:\n{body}")
    return "\n".join(parts)


def retrieve_context(retriever: ContextRetriever | None, screen: str, hint: str = "") -> tuple[str, list[str], str]:
    """Повертає (текст контексту, посилання, запит). Помилки пошуку не зупиняють граф."""
    query = build_kb_query(screen, hint)
    if retriever is None:
        return NO_CONTEXT, [], query
    try:
        hits = retriever.query(query, top_k=KB_CONTEXT_TOP_K)
    except Exception as exc:  # noqa: BLE001 - база знань недоступна: працюємо без неї
        return f"(база знань недоступна: {type(exc).__name__})", [], query
    accepted = [h for h in hits if float(h.get("distance", 1.0)) <= retriever.max_distance]
    citations: list[str] = []
    for h in accepted:
        if h["citation"] not in citations:
            citations.append(h["citation"])
    return format_kb_context(accepted), citations, query


def filter_kb_refs(refs: Any, allowed: list[str]) -> list[str]:
    """Лишає у звіті тільки ті посилання, які справді повернула база знань."""
    allowed_set = set(allowed or [])
    return [r for r in (refs or []) if r in allowed_set]


def make_kb_context_node(retriever: ContextRetriever | None):
    """Створює вузол графа kb_context із замкненим пошуком у базі знань."""

    def kb_context(ctx: Context, node_input: str):
        screen = str(node_input)
        text, citations, query = retrieve_context(retriever, screen, str(ctx.state.get("screen_hint", "")))
        ctx.state["kb_context"] = text
        ctx.state["kb_citations"] = citations
        ctx.state["kb_query"] = query
        return Event(output=screen)

    return kb_context
