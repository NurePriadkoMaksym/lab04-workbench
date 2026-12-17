"""Вузол контексту бази знань у графі агентів (ЛР 2 -> ЛР 3)."""

import pytest

from app.kb_context import NO_CONTEXT, build_kb_query
from app.workflow import build_workflow
from tests.demo_support import build_kb, demo_script
from tests.fake_llm import ScriptedLlm, node_sequence, run_workflow
from tests.fixtures import SCREEN

AUDITORS = {"perceivable_auditor", "operable_auditor", "understandable_auditor"}


class BrokenKb:
    max_distance = 0.5

    def query(self, *a, **k):
        raise ConnectionError("chroma down")


@pytest.mark.asyncio
async def test_context_node_feeds_report_writer(tmp_path):
    import shutil

    from tests.demo_support import DEMO_VAULT

    vault = tmp_path / "v"
    shutil.copytree(DEMO_VAULT, vault)
    llm = ScriptedLlm(script=demo_script())
    events, state = await run_workflow(build_workflow(llm, retriever=build_kb(vault)), SCREEN)
    seq = node_sequence(events)
    # вузол контексту стоїть між перевіркою запиту і паралельними аудиторами
    assert seq[:2] == ["validate_request", "kb_context"]
    assert set(seq[2:5]) == AUDITORS
    # контекст потрапив у стан і в інструкцію report_writer (агент, що використовує контекст)
    assert "[[Принципи UI Tasky#Доступність]]" in state["kb_citations"]
    writer = next(c["system"] for c in llm.calls if c["role"] == "report_writer")
    assert "КОНТЕКСТ ПРОЄКТУ З БАЗИ ЗНАНЬ" in writer and "aria-label" in writer
    # аудитори контексту не отримують (їхня задача — лише екран)
    auditor = next(c["system"] for c in llm.calls if c["role"] == "perceivable_auditor")
    assert "aria-label" not in auditor
    # у звіті лишилось лише справжнє посилання, вигадане [[Вигадана нотатка]] вилучено
    refs = state["final_report"]["report"]["kb_refs"]
    assert refs == ["[[Принципи UI Tasky#Доступність]]"]
    assert "## Контекст проєкту (база знань)" in state["final_report"]["markdown"]


@pytest.mark.asyncio
async def test_graph_works_when_kb_unavailable():
    llm = ScriptedLlm(script=demo_script())
    _, state = await run_workflow(build_workflow(llm, retriever=BrokenKb()), SCREEN)
    assert state["kb_context"].startswith("(база знань недоступна")
    assert state["kb_citations"] == []
    assert state["final_report"]["status"] == "approved"
    assert state["final_report"]["report"]["kb_refs"] == []

    _, state = await run_workflow(build_workflow(ScriptedLlm(script=demo_script())), SCREEN)
    assert state["kb_context"] == NO_CONTEXT


def test_kb_query_strips_markup():
    q = build_kb_query('<button className="btn-primary px-4"><Search /></button> Увійти', "сторінка входу")
    assert "className" not in q and "<" not in q
    assert "сторінка входу" in q and "Увійти" in q
    assert len(build_kb_query("x" * 5000)) <= 400
