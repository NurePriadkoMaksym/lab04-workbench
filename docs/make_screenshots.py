"""Знімки екрана для звіту (Playwright): демо-режим і вкладка історії справжнього режиму.

Ключ API ніде не відображається: інтерфейс його не показує, а журнал не зберігає.
Запуск (після uv sync --group e2e і playwright install chromium):
  uv run python docs/make_screenshots.py            # лише демо-режим
  uv run python docs/make_screenshots.py --real     # + вкладка історії справжнього режиму
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "docs" / "img"
SCREEN = (ROOT / "samples" / "tasky_auth.tsx").read_text(encoding="utf-8")


def start(app: str, env: dict) -> tuple[subprocess.Popen, str]:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "streamlit", "run", app, "--server.port", str(port),
                             "--server.headless", "true"], cwd=ROOT, env={**os.environ, **env},
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    for _ in range(80):
        try:
            urllib.request.urlopen(f"{url}/_stcore/health", timeout=1)
            return proc, url
        except OSError:
            time.sleep(0.5)
    proc.kill()
    raise RuntimeError("server did not start")


def demo(page, url: str) -> None:
    page.goto(url)
    expect(page.get_by_text("Демонстраційний режим")).to_be_visible(timeout=30_000)
    chat = page.get_by_placeholder("Наприклад: які принципи UI прийнято в Tasky?")
    chat.fill("Які вимоги доступності до кнопок з іконками?")
    chat.press("Enter")
    page.get_by_text("Джерела (").click()
    time.sleep(1)
    page.screenshot(path=IMG / "ui_kb_chat.png", full_page=True)

    page.get_by_role("tab", name="Команда агентів").click()
    page.get_by_label("Назва екрана або маршрут (для пошуку контексту в базі знань)").fill("/login — AuthPage")
    page.get_by_label("HTML, код або текстовий опис екрана").fill(SCREEN)
    page.get_by_role("button", name="Запустити аудит").click()
    expect(page.get_by_text("Готово:")).to_be_visible(timeout=30_000)
    page.get_by_text("Готово:").click()  # розгорнути st.status з ходом роботи агентів
    page.get_by_text("Хід роботи агентів (трасування)").click()
    time.sleep(1)
    page.screenshot(path=IMG / "ui_team_run.png", full_page=True)

    page.get_by_role("button", name="Зберегти в базу знань (Inbox/)").click()
    expect(page.get_by_text("Не збережено")).to_be_visible(timeout=10_000)
    page.get_by_text("Людина в циклі: запис у базу знань").scroll_into_view_if_needed()
    page.screenshot(path=IMG / "ui_hitl_refused.png")
    page.get_by_text("Я перевірив(ла) звіт і погоджую його запис у базу знань").click()
    page.get_by_role("button", name="Зберегти в базу знань (Inbox/)").click()
    expect(page.get_by_text("Збережено в базу знань")).to_be_visible(timeout=10_000)
    page.screenshot(path=IMG / "ui_hitl_saved.png")


def real_all(page, url: str) -> None:
    """Усі вкладки зі справжньою моделлю: питання до БЗ, аудит сторінки TaskyWeb, історія."""
    page.goto(url)
    chat = page.get_by_placeholder("Наприклад: які принципи UI прийнято в Tasky?")
    expect(chat).to_be_visible(timeout=60_000)
    chat.fill("Які вимоги до кнопок з іконками і повідомлень про помилки в інтерфейсі Tasky?")
    chat.press("Enter")
    page.get_by_text("Джерела (").click(timeout=90_000)
    time.sleep(1)
    page.screenshot(path=IMG / "real_kb_chat.png", full_page=True)

    page.get_by_role("tab", name="Команда агентів").click()
    page.get_by_label("Назва екрана або маршрут (для пошуку контексту в базі знань)").fill(
        "/invitations/accept — прийняття запрошення до команди")
    page.get_by_label("HTML, код або текстовий опис екрана").fill(
        (ROOT / "samples" / "tasky_invitation.tsx").read_text(encoding="utf-8"))
    page.get_by_role("button", name="Запустити аудит").click()
    expect(page.get_by_text("Готово:")).to_be_visible(timeout=240_000)
    page.get_by_text("Готово:").click()
    time.sleep(1)
    page.get_by_text("Готово:").evaluate("e => e.scrollIntoView({block: 'start'})")
    time.sleep(0.5)
    page.screenshot(path=IMG / "real_team_status.png")
    page.get_by_text("Контекст з бази знань:").scroll_into_view_if_needed()
    page.screenshot(path=IMG / "real_team_report.png")
    page.get_by_text("Людина в циклі: запис у базу знань").scroll_into_view_if_needed()
    page.screenshot(path=IMG / "real_team_hitl.png")

    page.get_by_role("tab", name="Історія і метрики").click()
    expect(page.get_by_text("Журнал запусків і метрики")).to_be_visible(timeout=30_000)
    time.sleep(2)
    page.screenshot(path=IMG / "ui_history_real.png")


def real_history(page, url: str) -> None:
    page.goto(url)
    page.get_by_role("tab", name="Історія і метрики").click()
    expect(page.get_by_text("Журнал запусків і метрики")).to_be_visible(timeout=60_000)
    time.sleep(2)
    page.screenshot(path=IMG / "ui_history_real.png", full_page=True)


def main() -> None:
    IMG.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 900}, locale="uk-UA")
        if "--no-demo" not in sys.argv:
            proc, url = start("tests/demo_app.py", {"WORKBENCH_DEMO_DIR": tempfile.mkdtemp(), "PYTHONPATH": str(ROOT)})
            try:
                demo(page, url)
            finally:
                proc.terminate()
        if "--real" in sys.argv or "--real-all" in sys.argv:
            proc, url = start("streamlit_app.py", {"PYTHONPATH": str(ROOT)})
            try:
                (real_all if "--real-all" in sys.argv else real_history)(page, url)
            finally:
                proc.terminate()
        browser.close()
    print("saved to", IMG)


if __name__ == "__main__":
    main()
