"""Тести інтерфейсу через streamlit.testing.v1.AppTest (демо-режим, без API)."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from tests.fixtures import SCREEN

ROOT = Path(__file__).resolve().parent.parent
DEMO = str(ROOT / "tests" / "demo_app.py")
REAL = str(ROOT / "streamlit_app.py")
TIMEOUT = 60


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("WORKBENCH_DEMO_DIR", str(tmp_path))
    monkeypatch.setenv("WORKBENCH_MAX_AUDITS", "2")
    at = AppTest.from_file(DEMO, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, at.exception
    return at


def _run_audit(at):
    at.text_area(key="screen_text").set_value(SCREEN)
    at.text_input(key="screen_hint").set_value("сторінка входу")
    at.button(key="run_audit").click().run()
    assert not at.exception, at.exception
    return at


def test_three_tabs(app):
    assert [t.label for t in app.tabs] == ["📚 База знань", "🤖 Команда агентів", "📊 Історія і метрики"]
    assert "Демонстраційний режим" in app.sidebar.warning[0].value


def test_chat_with_sources_keeps_history(app):
    app.chat_input(key="kb_question").set_value("Які вимоги доступності до кнопок?").run()
    app.chat_input(key="kb_question").set_value("А які компоненти UI?").run()
    assert not app.exception
    messages = app.chat_message
    assert len(messages) == 4  # історія чату пережила повторні виконання скрипта
    assert "[[" in messages[1].markdown[0].value
    assert any("obsidian://open" in m.value for m in app.markdown)


def test_run_team_shows_result_and_export(app):
    _run_audit(app)
    assert any("Звіт аудиту" in m.value or "Аудит доступності" in m.value for m in app.markdown)
    assert app.metric[0].value  # бічна панель
    statuses = [m.value for m in app.metric if m.label == "Статус"]
    assert statuses == ["схвалено рецензентом"]
    assert len(app.get("download_button")) >= 1  # звіт .md (і CSV на вкладці історії)
    assert any(df.value.shape[0] >= 1 for df in app.dataframe)  # трасування / журнал


def test_human_in_the_loop(app, tmp_path):
    _run_audit(app)
    inbox = tmp_path / "demo_vault" / "Inbox"
    save = [b for b in app.button if b.key and b.key.startswith("save_")][0]
    save.click().run()  # без підтвердження
    assert any("Не збережено" in w.value for w in app.warning)
    assert not inbox.exists() or not list(inbox.glob("*.md"))

    approve = [c for c in app.checkbox if c.key.startswith("approve_")][0]
    approve.check().run()
    [b for b in app.button if b.key and b.key.startswith("save_")][0].click().run()
    assert not app.exception
    assert len(list(inbox.glob("*.md"))) == 1
    assert any("Збережено в базу знань" in s.value for s in app.success)


def test_session_limit_disables_run(app):
    _run_audit(app)
    _run_audit(app)
    app.run()
    assert app.button(key="run_audit").disabled
    assert any("Ліміт аудитів" in w.value for w in app.warning)


def test_missing_config_message(monkeypatch):
    for var in ("GEMINI_API_KEY", "OBSIDIAN_VAULT", "KB_VAULT", "CHROMA_PATH"):
        monkeypatch.setenv(var, "")
    at = AppTest.from_file(REAL, default_timeout=TIMEOUT).run()
    assert not at.exception
    text = at.error[0].value
    assert "GEMINI_API_KEY" in text and "OBSIDIAN_VAULT" in text and "CHROMA_PATH" in text
    assert not at.tabs  # без конфігурації робоче місце не стартує
