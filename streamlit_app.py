"""Робоче місце UX-дизайнера (справжній режим): Gemini + база знань Obsidian/Chroma.

Запуск: uv run streamlit run streamlit_app.py
"""

import streamlit as st

from workbench.config import Settings
from workbench.service import WorkbenchService
from workbench.ui import render, render_config_error

st.set_page_config(page_title="A11y Workbench", page_icon="♿", layout="wide")

settings = Settings.from_env()
problems = settings.problems()


@st.cache_resource(show_spinner="Підключення до бази знань і моделі…")
def get_service() -> WorkbenchService:
    # Один сервіс на процес: клієнт Chroma, модель і з'єднання SQLite не
    # створюються заново при кожному повторному виконанні скрипта.
    return WorkbenchService.from_settings(settings)


if problems:
    render_config_error(problems)
    st.stop()

try:
    service = get_service()
except Exception as exc:  # noqa: BLE001 - напр. індекс зроблено іншою моделлю ембедингів
    render_config_error([f"Не вдалося підключитися: {type(exc).__name__}: {exc}"])
    st.stop()

render(service, max_audits=settings.max_audits, max_questions=settings.max_questions)
