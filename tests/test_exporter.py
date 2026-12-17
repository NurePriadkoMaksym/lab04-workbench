"""Експортер артефакту етапу і запис у базу знань (людина в циклі, без перезапису)."""

from datetime import date

import pytest

from tests.fixtures import GOOD_REPORT
from workbench.exporter import HumanApprovalRequired, audit_filename, render_audit_markdown, save_to_inbox

FINAL = {"status": "approved", "rounds": 1, "report": {**GOOD_REPORT, "kb_refs": ["[[Принципи UI Tasky#Доступність]]"]}}


def test_export_markdown_format_for_developer():
    md = render_audit_markdown(FINAL, {"run_id": 7, "model": "m"})
    head, body = md.split("\n---\n", 1)[0], md
    # властивості YAML для Obsidian і фільтрації звітів
    assert head.startswith("---\ntype: a11y-audit-report")
    assert "conformance: fails_A" in head and "violations: 5" in head and "run_id: 7" in head
    # таблиця з критеріями X.Y.Z, впорядкована від critical
    rows = [line for line in body.splitlines() if line.startswith("| ") and line[2].isdigit()]
    assert len(rows) == 5 and "2.1.1 Keyboard" in rows[0] and "critical" in rows[0]
    # чек-лист GitHub для наступного етапу (конструювання)
    tasks = [line for line in body.splitlines() if line.startswith("- [ ] **")]
    assert len(tasks) == 5 and tasks[0].startswith("- [ ] **2.1.1 Keyboard** (A, critical)")
    assert "[[Принципи UI Tasky#Доступність]]" in body
    assert audit_filename("Форма входу!", date(2026, 12, 17)) == "a11y-audit_форма-входу_2026-12-17.md"


def test_export_rejected_run_is_impossible():
    with pytest.raises(ValueError):
        render_audit_markdown({"status": "rejected", "rounds": 0, "reasons": ["коротко"]})


def test_save_to_inbox_requires_approval_and_never_overwrites(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    with pytest.raises(HumanApprovalRequired):
        save_to_inbox(vault, "Аудит", "# A", approved=False)
    assert not (vault / "Inbox").exists()

    first = save_to_inbox(vault, "Аудит", "# A", approved=True)
    second = save_to_inbox(vault, "Аудит", "# B", approved=True)
    assert first.name == "Аудит.md" and second.name == "Аудит (2).md"
    assert "# A" in first.read_text(encoding="utf-8")  # перший файл не перезаписано
    assert first.read_text(encoding="utf-8").startswith("---\ntags: [inbox, a11y-audit]")
    with pytest.raises(ValueError):
        save_to_inbox(vault, "../..", "x", approved=True)
