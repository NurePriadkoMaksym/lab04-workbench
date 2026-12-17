"""Сценарії UC3 і UC4: експорт артефакту етапу і запис погодженого результату в базу знань.

Артефакт етапу (варіант 10) — звіт аудиту доступності .md. Наступний етап ЖЦ —
конструювання (розробник фронтенду), тому звіт має:
  * властивості YAML (screen, wcag, conformance, кількість порушень) — для
    фільтрації звітів і для Obsidian;
  * таблицю порушень (критерій X.Y.Z, рівень, серйозність, елемент, виправлення);
  * чек-лист завдань «- [ ]» у форматі GitHub Flavored Markdown — його
    вставляють в issue/PR, і GitHub показує прогрес виконання.

Запис у базу знань — лише в Inbox/ сховища, лише з approved=True і без
перезапису наявних файлів (до назви додається « (2)», « (3)» ...).
"""

from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path
from typing import Any

INBOX_DIR = "Inbox"
_SEVERITY_ORDER = {"critical": 0, "serious": 1, "moderate": 2, "minor": 3}
_STATUS_TEXT = {
    "approved": "схвалено рецензентом (report_critic)",
    "max_rounds": "досягнуто ліміту доопрацювань — перевірте вручну",
    "needs_human_review": "потребує перевірки людиною",
    "rejected": "запит відхилено",
}


class HumanApprovalRequired(PermissionError):
    """Спроба записати результат у базу знань без явного підтвердження людини."""


def slugify(text: str, max_len: int = 40) -> str:
    text = re.sub(r"[^\w\s-]", "", text.lower(), flags=re.UNICODE)
    text = re.sub(r"[\s_]+", "-", text).strip("-")
    return text[:max_len].strip("-") or "screen"


def audit_filename(screen_title: str, when: date | None = None) -> str:
    when = when or date.today()
    return f"a11y-audit_{slugify(screen_title)}_{when.isoformat()}.md"


def _cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def _yaml_str(value: str) -> str:
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def render_audit_markdown(final: dict, meta: dict | None = None, front_matter: bool = True) -> str:
    """Формує артефакт етапу з підсумкового FinalReport (dict) графа."""
    meta = meta or {}
    report = final.get("report")
    if final.get("status") == "rejected" or not report:
        raise ValueError("Немає звіту для експорту: запит відхилено або аудит не завершено")
    violations = sorted(report.get("violations", []), key=lambda v: _SEVERITY_ORDER.get(v.get("severity"), 9))
    counts = {s: sum(v.get("severity") == s for v in violations) for s in _SEVERITY_ORDER}
    generated = meta.get("generated") or datetime.now().isoformat(timespec="seconds")
    lines: list[str] = []
    if front_matter:
        lines += [
            "---",
            "type: a11y-audit-report",
            "standard: WCAG 2.2",
            f"screen: {_yaml_str(report.get('screen_title', ''))}",
            f"conformance: {report.get('conformance', 'unknown')}",
            f"status: {final.get('status')}",
            f"violations: {len(violations)}",
            f"critical: {counts['critical']}",
            f"serious: {counts['serious']}",
            f"generated: {generated}",
            f"run_id: {meta.get('run_id', '')}",
            f"model: {_yaml_str(meta.get('model', ''))}",
            "kb_refs:",
            *[f"  - {_yaml_str(r)}" for r in report.get("kb_refs", [])],
            "---",
        ]
    lines += [
        f"# Звіт аудиту доступності (WCAG 2.2): {report.get('screen_title', '')}",
        "",
        f"- **Відповідність:** `{report.get('conformance')}`",
        f"- **Статус аудиту:** {_STATUS_TEXT.get(final.get('status'), final.get('status'))}; чернеток: {final.get('rounds')}",
        f"- **Порушень:** {len(violations)} (critical {counts['critical']}, serious {counts['serious']}, "
        f"moderate {counts['moderate']}, minor {counts['minor']})",
        "",
        "## Висновок",
        "",
        report.get("summary", ""),
        "",
        "## Порушення",
        "",
        "| # | Критерій | Рівень | Серйозність | Елемент | Проблема | Виправлення |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, v in enumerate(violations, 1):
        lines.append(
            f"| {i} | {_cell(v['criterion'])} {_cell(v.get('criterion_name', ''))} | {v.get('level')} | "
            f"{v.get('severity')} | {_cell(v.get('element', ''))} | {_cell(v.get('issue', ''))} | {_cell(v.get('fix', ''))} |"
        )
    lines += ["", "## Завдання для розробника", ""]
    lines += [
        f"- [ ] **{v['criterion']} {v.get('criterion_name', '')}** ({v.get('level')}, {v.get('severity')}) — "
        f"`{_cell(v.get('element', ''))}`: {_cell(v.get('fix', ''))}"
        for v in violations
    ] or ["- [x] Порушень рівнів A/AA не виявлено"]
    if report.get("priority_fixes"):
        lines += ["", "## Першочергові виправлення", ""]
        lines += [f"{i}. {p}" for i, p in enumerate(report["priority_fixes"], 1)]
    if report.get("kb_refs"):
        lines += ["", "## Контекст проєкту (база знань)", ""]
        lines += [f"- {r}" for r in report["kb_refs"]]
    if final.get("critic_issues") and final.get("status") != "approved":
        lines += ["", "## Невирішені зауваження рецензента", ""]
        lines += [f"- {x}" for x in final["critic_issues"]]
    if final.get("removed_violations"):
        lines += ["", "## Вилучено детермінованою перевіркою", ""]
        lines += [f"- {x}" for x in final["removed_violations"]]
    lines += [
        "",
        "---",
        "*Звіт підготовлено мультиагентною системою (3 аудитори, укладач, рецензент) і перевірено "
        "детермінованими правилами WCAG 2.2. Остаточне рішення — за UX-дизайнером.*",
        "",
    ]
    return "\n".join(lines)


def _unique_path(folder: Path, stem: str) -> Path:
    candidate = folder / f"{stem}.md"
    n = 2
    while candidate.exists():
        candidate = folder / f"{stem} ({n}).md"
        n += 1
    return candidate


def save_to_inbox(vault: Path, title: str, body_markdown: str, *, approved: bool, source: str = "") -> Path:
    """Записує погоджений результат у <vault>/Inbox/<title>.md без перезапису наявних файлів."""
    if approved is not True:
        raise HumanApprovalRequired("Запис у базу знань можливий лише після явного підтвердження людиною")
    safe = re.sub(r'[\\/:*?"<>|#^\[\]]', "", title).strip().strip(".")
    if not safe:
        raise ValueError(f"Неприпустима назва нотатки: {title!r}")
    inbox = (Path(vault) / INBOX_DIR).resolve()
    inbox.mkdir(parents=True, exist_ok=True)
    target = _unique_path(inbox, safe[:120])
    if not target.resolve().is_relative_to(inbox):
        raise ValueError("Запис дозволено лише в Inbox/")
    note = (
        "---\n"
        "tags: [inbox, a11y-audit]\n"
        f"source: {_yaml_str(source or 'workbench, approved by human')}\n"
        f"updated: {date.today().isoformat()}\n"
        "---\n"
        f"{body_markdown.strip()}\n"
    )
    with open(target, "x", encoding="utf-8") as fh:  # "x" — ніколи не перезаписує
        fh.write(note)
    return target
