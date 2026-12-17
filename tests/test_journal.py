"""Журнал запусків у SQLite: метрики, оцінка, експорт CSV."""

import csv
import io

import pytest

from workbench.journal import Journal


def _journal(tmp_path):
    j = Journal(tmp_path / "w.db")
    a = j.add_run("audit", screen="login", llm_calls=5, tokens=1000, elapsed_s=10, violations=4,
                  route=["validate_request", "kb_context"], status="approved", reviewed=1)
    b = j.add_run("audit", screen="team", llm_calls=7, tokens=3000, elapsed_s=20, status="max_rounds")
    j.add_run("kb", screen="питання", llm_calls=1, status="found")
    return j, a, b


def test_metrics_and_rating(tmp_path):
    j, a, b = _journal(tmp_path)
    j.rate(a, 1, "корисно")
    j.rate(b, -1)
    j.mark_saved(a, "Inbox/Аудит.md")
    j.mark_exported(a)
    m = j.metrics()
    assert (m.runs, m.audits, m.questions) == (3, 2, 1)
    assert m.avg_llm_calls == 6 and m.avg_elapsed_s == 15
    assert m.rated == 2 and m.positive_share == 50.0
    assert m.saved_to_kb == 1 and m.exported == 1
    assert j.get(a)["route"] == "validate_request -> kb_context"
    with pytest.raises(ValueError):
        j.rate(a, 5)
    with pytest.raises(KeyError):
        j.rate(999, 1)
    j.close()


def test_csv_export(tmp_path):
    j, a, _ = _journal(tmp_path)
    j.rate(a, 1)
    rows = list(csv.DictReader(io.StringIO(j.to_csv())))
    assert [r["id"] for r in rows] == ["1", "2", "3"]  # хронологічний порядок
    assert rows[0]["rating"] == "1" and rows[0]["kind"] == "audit" and rows[2]["kind"] == "kb"
    assert "GEMINI_API_KEY" not in j.to_csv()
    j.close()
