"""Справжні запуски робочого місця (Gemini + власна база знань) через сервісний шар.

Кожен аудит пишеться в журнал workbench.db (як із інтерфейсу), трасування —
у results/traces/run_<id>.json, журнал експортується в results/runs.csv.
Оцінки (👍/👎) ставить людина у вкладці «Історія і метрики».

  uv run python scripts/real_runs.py                       # усі екрани з samples/
  uv run python scripts/real_runs.py tasky_auth.tsx q1_login.html
  uv run python scripts/real_runs.py --questions           # додатково питання до БЗ
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from workbench.config import Settings  # noqa: E402
from workbench.service import WorkbenchService  # noqa: E402

HINTS = {
    "tasky_auth.tsx": "/login, /register — сторінка входу і реєстрації (AuthPage)",
    "tasky_dashboard.tsx": "/ — дашборд зі списком команд і створенням команди",
    "tasky_team.tsx": "/teams/:teamId — команда: учасники, запрошення, проєкти",
    "tasky_project.tsx": "/teams/:teamId/projects/:projectId — канбан-дошка проєкту",
    "tasky_taskdetails.tsx": "деталі завдання: коментарі, виконавці, мітки",
    "tasky_invitation.tsx": "/invitations/accept — прийняття запрошення до команди",
    "tasky_layout.tsx": "AppLayout: шапка і навігація, StatusMessage, EmptyState",
}
QUESTIONS = [
    "Які принципи UI прийнято в клієнтській частині Tasky?",
    "Які ролі є в команді і що кожна з них може робити в інтерфейсі?",
    "Які статуси завдань показує канбан-дошка?",
]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("samples", nargs="*")
    p.add_argument("--questions", action="store_true")
    p.add_argument("--pause", type=float, default=20.0, help="пауза між запусками (квота free tier)")
    a = p.parse_args()

    settings = Settings.from_env()
    if settings.problems():
        sys.exit("; ".join(settings.problems()))
    svc = WorkbenchService.from_settings(settings)
    names = a.samples or sorted(x.name for x in (ROOT / "samples").iterdir())
    traces = ROOT / "results" / "traces"
    traces.mkdir(parents=True, exist_ok=True)

    for i, name in enumerate(names):
        text = (ROOT / "samples" / name).read_text(encoding="utf-8")
        hint = HINTS.get(name, Path(name).stem)
        print(f"\n=== {name} ({len(text)} символів)")
        r = svc.run_audit(text, hint, lambda e: print(f"  {e.t:6.1f}s {e.node:24} {e.detail} {e.route or ''}"))
        report = r.final.get("report") or {}
        print(f"  -> run #{r.run_id}: {r.status}, LLM {r.llm_calls}, токенів {r.tokens}, {r.elapsed_s} с, "
              f"порушень {len(report.get('violations', []))}, джерел БЗ {len(r.kb_citations)}, kb_refs {report.get('kb_refs')}")
        for w in r.warnings:
            print("  !", w)
        trace = {"run_id": r.run_id, "sample": name, "hint": hint, "status": r.status, "llm_calls": r.llm_calls,
                 "tokens": r.tokens, "elapsed_s": r.elapsed_s, "reviewed": r.reviewed, "route": r.route,
                 "kb_citations": r.kb_citations, "warnings": r.warnings, "error": r.error,
                 "events": [asdict(e) for e in r.events], "final": r.final}
        (traces / f"run_{r.run_id:03d}.json").write_text(json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
        if r.exportable:
            fname, md = svc.export_artifact(r)
            (ROOT / "results" / "artifacts").mkdir(exist_ok=True)
            (ROOT / "results" / "artifacts" / f"run_{r.run_id:03d}_{fname}").write_text(md, encoding="utf-8")
        if i < len(names) - 1:
            time.sleep(a.pause)

    if a.questions:
        for q in QUESTIONS:
            ans = svc.ask_kb(q)
            print(f"\n? {q}\n{ans.answer}\n  джерела: {[s.citation for s in ans.sources]}")
            time.sleep(5)

    (ROOT / "results" / "runs.csv").write_text(svc.export_csv(), encoding="utf-8-sig")
    print("\nЖурнал експортовано: results/runs.csv")


if __name__ == "__main__":
    main()
