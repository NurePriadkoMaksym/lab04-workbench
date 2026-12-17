"""Наскрізний тест Playwright для демонстраційного режиму (просунутий крок 14).

Піднімає `streamlit run tests/demo_app.py` у тимчасовому каталозі даних і
проходить основний сценарій у справжньому браузері: питання до бази знань ->
аудит екрана -> спроба зберегти без підтвердження -> збереження з
підтвердженням -> журнал.

Запуск: uv sync --group e2e; uv run playwright install chromium;
        uv run pytest tests/e2e -m e2e
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

pytest.importorskip("playwright")
pytestmark = pytest.mark.e2e

ROOT = Path(__file__).resolve().parents[2]


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def demo_server(tmp_path_factory):
    data = tmp_path_factory.mktemp("demo")
    port = _free_port()
    env = {**os.environ, "WORKBENCH_DEMO_DIR": str(data), "PYTHONPATH": str(ROOT)}
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "tests/demo_app.py", "--server.port", str(port),
         "--server.headless", "true"],
        cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    for _ in range(60):
        try:
            urllib.request.urlopen(f"{url}/_stcore/health", timeout=1)
            break
        except OSError:
            time.sleep(0.5)
    else:
        proc.kill()
        pytest.fail("streamlit demo server did not start")
    yield url, data
    proc.terminate()
    proc.wait(timeout=10)


def test_demo_end_to_end(demo_server, page):
    from playwright.sync_api import expect

    url, data = demo_server
    page.goto(url)
    expect(page.get_by_text("Демонстраційний режим")).to_be_visible(timeout=30_000)

    # UC1: питання до бази знань
    chat = page.get_by_placeholder("Наприклад: які принципи UI прийнято в Tasky?")
    chat.fill("Які вимоги доступності до кнопок?")
    chat.press("Enter")
    expect(page.get_by_text("Джерела (")).to_be_visible(timeout=20_000)

    # UC2: аудит прикладу екрана
    page.get_by_role("tab", name="Команда агентів").click()
    page.get_by_label("HTML, код або текстовий опис екрана").fill(
        '<form><img src="logo.png"><input placeholder="Email"><div onclick="go()">Увійти</div></form>')
    page.get_by_role("button", name="Запустити аудит").click()
    expect(page.get_by_text("Готово: схвалено рецензентом")).to_be_visible(timeout=30_000)
    expect(page.get_by_role("button", name="Завантажити звіт аудиту (.md)")).to_be_visible()

    # UC4: людина в циклі
    page.get_by_role("button", name="Зберегти в базу знань (Inbox/)").click()
    expect(page.get_by_text("Не збережено")).to_be_visible(timeout=10_000)
    assert not list((data / "demo_vault").glob("Inbox/*.md"))
    page.get_by_text("Я перевірив(ла) звіт і погоджую його запис у базу знань").click()
    page.get_by_role("button", name="Зберегти в базу знань (Inbox/)").click()
    expect(page.get_by_text("Збережено в базу знань")).to_be_visible(timeout=10_000)
    assert len(list((data / "demo_vault").glob("Inbox/*.md"))) == 1

    # UC5: журнал
    page.get_by_role("tab", name="Історія і метрики").click()
    expect(page.get_by_role("button", name="Експорт журналу (CSV)")).to_be_visible()
