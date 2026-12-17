"""Демонстраційний режим робочого місця: підмінні моделі і демо-база знань.

Запуск: PYTHONPATH=. uv run streamlit run tests/demo_app.py
(PowerShell: $env:PYTHONPATH="."; uv run streamlit run tests/demo_app.py)

Ключ API і справжня база знань не потрібні; дані пишуться в каталог
WORKBENCH_DEMO_DIR (за замовчуванням .demo_data/).
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:  # дозволяє запуск і без PYTHONPATH=.
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from tests.demo_support import build_demo_service  # noqa: E402
from workbench.ui import render  # noqa: E402

st.set_page_config(page_title="A11y Workbench (demo)", page_icon="♿", layout="wide")

DATA_DIR = os.getenv("WORKBENCH_DEMO_DIR", str(ROOT / ".demo_data"))


@st.cache_resource(show_spinner="Підготовка демо-режиму…")
def get_demo_service(data_dir: str):
    # data_dir — ключ кешу: кожен тест AppTest отримує свій сервіс і журнал
    return build_demo_service(Path(data_dir))


render(
    get_demo_service(DATA_DIR),
    max_audits=int(os.getenv("WORKBENCH_MAX_AUDITS", "5")),
    max_questions=int(os.getenv("WORKBENCH_MAX_QUESTIONS", "30")),
    demo=True,
)
