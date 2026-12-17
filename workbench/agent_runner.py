"""Сценарій UC2: запуск команди агентів з подіями ходу роботи і трасуванням.

run_audit_events виконує граф ADK і для кожної події ADK викликає on_event з
коротким людиночитним описом (вузол, маршрут, виклик моделі, підсумок
виходу). Інтерфейс показує ці події в st.status; повне трасування
зберігається в результаті й журналі.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

NODE_LABELS = {
    "validate_request": "Перевірка запиту",
    "kb_context": "Контекст з бази знань",
    "perceivable_auditor": "Аудитор Perceivable (1.x.x)",
    "operable_auditor": "Аудитор Operable (2.x.x)",
    "understandable_auditor": "Аудитор Understandable/Robust (3.x.x, 4.1.x)",
    "audit_join": "Об'єднання знахідок",
    "report_writer": "Укладач звіту",
    "check_report": "Детермінована перевірка WCAG",
    "report_critic": "Рецензент звіту",
    "decide": "Рішення після рецензії",
    "build_report": "Підсумковий звіт",
}
LLM_NODES = {"perceivable_auditor", "operable_auditor", "understandable_auditor", "report_writer", "report_critic"}


@dataclass
class AgentEvent:
    t: float
    node: str
    label: str
    detail: str = ""
    route: str | None = None
    model_call: bool = False
    tokens: int = 0


@dataclass
class AuditRun:
    status: str
    final: dict
    markdown: str
    route: list[str]
    events: list[AgentEvent] = field(default_factory=list)
    llm_calls: int = 0
    tokens: int = 0
    elapsed_s: float = 0.0
    writer_rounds: int = 0
    kb_citations: list[str] = field(default_factory=list)
    kb_query: str = ""
    reviewed: bool = False
    error: str = ""


def _node_name(ev) -> str:
    path = ev.node_info.path if ev.node_info else ""
    return path.split("/")[-1].split("@")[0] if path else (ev.author or "")


def _as_dict(value: Any) -> dict:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            data = json.loads(value)
            return data if isinstance(data, dict) else {}
        except json.JSONDecodeError:
            return {}
    if hasattr(value, "model_dump"):
        return value.model_dump()
    return {}


def describe_output(node: str, output: Any, state_delta: dict | None = None) -> str:
    """Короткий підсумок виходу вузла для журналу ходу роботи."""
    data = _as_dict(output)
    state_delta = state_delta or {}
    if node == "validate_request":
        return "запит прийнято" if not data else "запит відхилено: " + "; ".join(data.get("reasons", []))
    if node == "kb_context":
        cites = state_delta.get("kb_citations")
        return f"знайдено джерел: {len(cites)}" if isinstance(cites, list) else "контекст підготовлено"
    if node.endswith("_auditor"):
        return f"порушень: {len(data.get('violations', []))}, виконано критеріїв: {len(data.get('passed', []))}"
    if node == "report_writer":
        return f"чернетка: {len(data.get('violations', []))} порушень, conformance={data.get('conformance')}"
    if node == "report_critic":
        return f"вердикт: {data.get('verdict')}, оцінка {data.get('score')}/10"
    if node == "check_report":
        return "знайдено помилки формату, повернення укладачу" if isinstance(output, str) else "формат WCAG коректний"
    if node == "audit_join":
        return "знахідки трьох аудиторів об'єднано"
    if node == "decide":
        return "рішення ухвалено"
    if node == "build_report":
        return f"статус: {data.get('status')}"
    return ""


async def run_audit_events(
    workflow,
    screen: str,
    screen_hint: str = "",
    on_event: Callable[[AgentEvent], None] | None = None,
) -> AuditRun:
    ss = InMemorySessionService()
    runner = Runner(node=workflow, app_name="workbench", session_service=ss)
    session = await ss.create_session(app_name="workbench", user_id="designer", state={"screen_hint": screen_hint})
    events: list[AgentEvent] = []
    llm_calls = tokens = 0
    t0 = time.perf_counter()
    error = ""
    try:
        async for ev in runner.run_async(
            user_id="designer",
            session_id=session.id,
            new_message=types.Content(role="user", parts=[types.Part(text=screen)]),
        ):
            node = _node_name(ev)
            item = AgentEvent(t=round(time.perf_counter() - t0, 2), node=node, label=NODE_LABELS.get(node, node))
            if ev.usage_metadata is not None and node in LLM_NODES:
                llm_calls += 1
                item.model_call = True
                item.tokens = int(ev.usage_metadata.total_token_count or 0)
                tokens += item.tokens
            if ev.actions and ev.actions.route is not None:
                item.route = str(ev.actions.route)
            if ev.output is not None:
                item.detail = describe_output(node, ev.output, dict(ev.actions.state_delta or {}) if ev.actions else {})
            elif ev.error_message:
                item.detail = f"помилка: {ev.error_message}"
            else:
                continue  # проміжні події без результату не показуємо
            events.append(item)
            if on_event:
                on_event(item)
    except Exception as exc:  # noqa: BLE001 - помилку моделі показуємо користувачу і пишемо в журнал
        error = f"{type(exc).__name__}: {str(exc)[:300]}"
    elapsed = round(time.perf_counter() - t0, 2)
    session = await ss.get_session(app_name="workbench", user_id="designer", session_id=session.id)
    state = dict(session.state) if session else {}
    final = state.get("final_report") or {}
    route = [e.node + (f"[{e.route}]" if e.route else "") for e in events]
    # Модель могла не повернути usage_metadata (підмінна модель): рахуємо виклики за вузлами
    if llm_calls == 0:
        llm_calls = sum(1 for e in events if e.node in LLM_NODES)
    return AuditRun(
        status=final.get("status", "error" if error else "unknown"),
        final=final,
        markdown=final.get("markdown", ""),
        route=route,
        events=events,
        llm_calls=llm_calls,
        tokens=tokens,
        elapsed_s=elapsed,
        writer_rounds=int(state.get("writer_rounds", 0) or 0),
        kb_citations=list(state.get("kb_citations", []) or []),
        kb_query=str(state.get("kb_query", "")),
        reviewed=any(e.node == "report_critic" for e in events),
        error=error,
    )
