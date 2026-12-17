"""Сервісний шар без Streamlit і без звернень до API."""

import pytest

from tests.demo_support import FakeTextLlm, demo_script
from tests.fixtures import SCREEN, bad_report
from workbench.exporter import HumanApprovalRequired
from workbench.limits import SessionLimits
from workbench.screen_input import UploadError


def test_kb_answer_has_sources_openable_in_obsidian(service):
    answer = service.ask_kb("Які вимоги доступності до кнопок з іконками і контрасту?")
    assert answer.found and answer.llm_calls == 1
    cited = [s for s in answer.sources if s.cited]
    assert cited and cited[0].citation in answer.answer  # посилання з відповіді є серед джерел
    assert cited[0].uri.startswith("obsidian://open?vault=demo_vault&file=")
    assert answer.invalid_citations == []
    row = service.runs("kb")[0]
    assert row["status"] == "found" and row["kb_sources"] == len(answer.sources)


def test_kb_answer_flags_invented_citations_and_not_found(make_service):
    svc = make_service(text_llm=FakeTextLlm(cite_unknown=True))
    answer = svc.ask_kb("принципи UI Tasky")
    assert answer.invalid_citations == ["[[Неіснуюча нотатка]]"]

    svc.kb.max_distance = 0.0  # жоден фрагмент не проходить поріг
    llm_before = len(svc.text_llm.prompts)
    answer = svc.ask_kb("погода в Харкові")
    assert not answer.found and answer.sources == []
    assert len(svc.text_llm.prompts) == llm_before  # модель не викликалась


def test_audit_uses_kb_context_and_mandatory_reviewer(service):
    seen = []
    result = service.run_audit(SCREEN, "сторінка входу", seen.append)
    assert result.status == "approved" and result.reviewed
    assert [e.node for e in seen][:2] == ["validate_request", "kb_context"]
    assert "report_critic" in [e.node for e in seen]  # рецензент обов'язково працював
    assert result.kb_citations and result.llm_calls == 5
    assert service.model.count("report_critic") == 1
    row = service.runs("audit")[0]
    assert row["reviewed"] == 1 and row["violations"] == 5 and row["status"] == "approved"


def test_unreviewed_report_needs_human_review(make_service):
    # укладач тричі повертає звіт з невалідними критеріями -> give_up, рецензент не викликається
    script = demo_script()
    script["report_writer"] = [bad_report()]
    svc = make_service(script=script)
    result = svc.run_audit(SCREEN)
    assert not result.reviewed and svc.model.count("report_critic") == 0
    assert result.status == "needs_human_review"
    assert any("рецензента" in w for w in result.warnings)


def test_save_to_kb_only_after_approval(service):
    result = service.run_audit(SCREEN, "login")
    with pytest.raises(HumanApprovalRequired):
        service.save_to_kb(result, approved=False)
    assert service.list_kb_audits() == []
    path = service.save_to_kb(result, approved=True)
    assert path.parent.name == "Inbox" and path.exists()
    assert service.runs("audit")[0]["saved_path"].startswith("Inbox/")
    name, text = service.export_artifact(result)
    assert name.endswith(".md") and "- [ ] **" in text


def test_rejected_request_is_not_exportable(service):
    result = service.run_audit("привіт")
    assert result.status == "rejected" and not result.exportable
    with pytest.raises(ValueError):
        service.export_artifact(result)


def test_upload_html_and_screenshot(service):
    item = service.prepare_upload("login.html", b"<script>alert(1)</script><form><input></form>")
    assert item.kind == "text" and "<script>" not in item.text and "<input>" in item.text
    shot = service.prepare_upload("screen.png", b"\x89PNG fake")
    assert shot.kind == "image" and "Опис знімка екрана" in shot.text
    assert service.text_llm.images == 1
    with pytest.raises(UploadError):
        service.prepare_upload("virus.exe", b"MZ")


def test_session_limits():
    state = {}
    limits = SessionLimits(state, max_audits=2, max_questions=1)
    assert limits.use_audit() and limits.use_audit() and not limits.use_audit()
    assert limits.audits_left == 0 and limits.use_question() and not limits.use_question()
