"""Спільні фікстури: демо-сервис у тимчасовому каталозі (без звернень до API)."""

from pathlib import Path

import pytest

from tests.demo_support import FakeTextLlm, build_demo_service


@pytest.fixture
def service(tmp_path: Path):
    svc = build_demo_service(tmp_path)
    yield svc
    svc.journal.close()


@pytest.fixture
def make_service(tmp_path: Path):
    created = []

    def _make(script=None, text_llm=None):
        svc = build_demo_service(tmp_path / f"s{len(created)}", script=script, text_llm=text_llm or FakeTextLlm())
        created.append(svc)
        return svc

    yield _make
    for svc in created:
        svc.journal.close()
