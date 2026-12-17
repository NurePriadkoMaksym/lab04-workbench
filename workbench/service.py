"""Сервісний шар робочого місця: один метод на кожен сценарій використання.

UC1 ask_kb            — питання до бази знань з посиланнями на нотатки Obsidian
UC2 prepare_upload    — завантаження HTML/коду або знімка екрана (додаткова функція)
    run_audit         — запуск команди агентів з подіями ходу роботи
UC3 export_artifact   — звіт аудиту .md для наступного етапу (розробник)
UC4 save_to_kb        — запис погодженого людиною звіту в Inbox/ сховища
UC5 rate_run, runs, metrics, export_csv — журнал запусків і метрики

Сервіс не імпортує Streamlit; інтерфейс не імпортує ADK, Chroma і SQLite.
"""

from __future__ import annotations

import asyncio
from concurrent.futures import ThreadPoolExecutor
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from app.workflow import build_workflow

from .agent_runner import AgentEvent, AuditRun, run_audit_events
from .config import Settings
from .exporter import HumanApprovalRequired, audit_filename, render_audit_markdown, save_to_inbox
from .journal import Journal, Metrics
from .kb_assistant import KbAnswer, KbAssistant
from .llm import TextLlm
from .screen_input import DESCRIBE_SYSTEM, ScreenInput, read_upload


@dataclass
class AuditResult:
    run_id: int
    screen_hint: str
    status: str
    final: dict
    markdown: str
    route: list[str]
    events: list[AgentEvent] = field(default_factory=list)
    llm_calls: int = 0
    tokens: int = 0
    elapsed_s: float = 0.0
    kb_citations: list[str] = field(default_factory=list)
    reviewed: bool = False
    warnings: list[str] = field(default_factory=list)
    error: str = ""

    @property
    def exportable(self) -> bool:
        return bool(self.final.get("report")) and self.status != "rejected"


class WorkbenchService:
    def __init__(self, *, model, kb, text_llm: TextLlm, journal: Journal, vault: Path,
                 model_name: str = "", mode: str = "real"):
        self.model = model
        self.kb = kb
        self.text_llm = text_llm
        self.journal = journal
        self.vault = Path(vault)
        self.model_name = model_name or getattr(model, "model", "")
        self.mode = mode
        self.workflow = build_workflow(model, retriever=kb)
        self.assistant = KbAssistant(kb, text_llm, self.vault)
        self._results: dict[int, AuditResult] = {}

    # ------------------------------------------------------------------ фабрика
    @classmethod
    def from_settings(cls, settings: Settings) -> WorkbenchService:
        """Справжній сервіс: Gemini, Chroma з ЛР 2, журнал SQLite."""
        import os

        os.environ.setdefault("GEMINI_API_KEY", settings.gemini_api_key)
        from google.adk.models import Gemini
        from google.genai import types

        from kb.embedder import make_embedder
        from kb.store import get_client, open_collection
        from kb.tools import KnowledgeBase

        from .llm import GeminiTextLlm

        embedder = make_embedder(settings.embed_model)
        collection = open_collection(get_client(settings.chroma_path), embedder, settings.collection)
        kb = KnowledgeBase(collection, embedder, vault=settings.vault)
        model = Gemini(model=settings.model,
                       retry_options=types.HttpRetryOptions(attempts=4, initial_delay=2.0))
        return cls(model=model, kb=kb, text_llm=GeminiTextLlm(settings.model, settings.gemini_api_key),
                   journal=Journal(settings.db_path), vault=settings.vault,
                   model_name=settings.model, mode="real")

    # ------------------------------------------------------------------ UC1
    def ask_kb(self, question: str, history: list[tuple[str, str]] | None = None) -> KbAnswer:
        if not question.strip():
            raise ValueError("Порожнє питання")
        try:
            answer = self.assistant.ask(question, history)
            err = ""
        except Exception as exc:  # noqa: BLE001
            answer, err = None, f"{type(exc).__name__}: {str(exc)[:300]}"
        self.journal.add_run(
            "kb", mode=self.mode, model=self.text_llm.model_name, screen=question[:120],
            input_chars=len(question), status=("found" if answer and answer.found else "not_found") if answer else "error",
            llm_calls=answer.llm_calls if answer else 0, tokens=answer.tokens if answer else 0,
            elapsed_s=answer.elapsed_s if answer else 0, kb_sources=len(answer.sources) if answer else 0, error=err,
        )
        if answer is None:
            raise RuntimeError(err)
        return answer

    # ------------------------------------------------------------------ UC2
    def prepare_upload(self, name: str, data: bytes) -> ScreenInput:
        """HTML/код — очищений текст; знімок екрана — текстовий опис від мультимодальної моделі."""
        item = read_upload(name, data)
        if item.kind == "image":
            reply = self.text_llm.describe_image(DESCRIBE_SYSTEM, item.image, item.mime_type)
            item.text = f"Опис знімка екрана «{name}» (згенеровано моделлю, перевірено дизайнером):\n{reply.text.strip()}"
        return item

    async def arun_audit(self, screen: str, screen_hint: str = "",
                         on_event: Callable[[AgentEvent], None] | None = None) -> AuditResult:
        run: AuditRun = await run_audit_events(self.workflow, screen, screen_hint, on_event)
        warnings: list[str] = []
        status = run.status
        # Обов'язковий рецензент: звіт без рецензії report_critic не вважається готовим
        if run.final.get("report") and not run.reviewed:
            status = "needs_human_review"
            warnings.append("Звіт не пройшов рецензента (report_critic): перевірте його вручну перед використанням")
        if status == "max_rounds":
            warnings.append("Рецензент не схвалив звіт за 3 раунди: див. невирішені зауваження")
        if run.error:
            warnings.append(f"Помилка під час виконання: {run.error}")
        report = run.final.get("report") or {}
        run_id = self.journal.add_run(
            "audit", mode=self.mode, model=self.model_name, screen=(screen_hint or report.get("screen_title", ""))[:120],
            input_chars=len(screen), status=status, llm_calls=run.llm_calls, tokens=run.tokens,
            elapsed_s=run.elapsed_s, writer_rounds=run.writer_rounds,
            violations=len(report.get("violations", [])) if report else None,
            conformance=report.get("conformance") if report else None,
            kb_sources=len(run.kb_citations), reviewed=int(run.reviewed), route=run.route, error=run.error,
        )
        result = AuditResult(
            run_id=run_id, screen_hint=screen_hint, status=status, final={**run.final, "status": status},
            markdown=run.markdown, route=run.route, events=run.events, llm_calls=run.llm_calls,
            tokens=run.tokens, elapsed_s=run.elapsed_s, kb_citations=run.kb_citations,
            reviewed=run.reviewed, warnings=warnings, error=run.error,
        )
        self._results[run_id] = result
        return result

    def run_audit(self, screen: str, screen_hint: str = "",
                  on_event: Callable[[AgentEvent], None] | None = None) -> AuditResult:
        coro = self.arun_audit(screen, screen_hint, on_event)
        try:
            asyncio.get_running_loop()
        except RuntimeError:  # звичайний випадок: Streamlit, CLI
            return asyncio.run(coro)
        # у потоці вже працює цикл подій (напр. Playwright, Jupyter): виконуємо в окремому потоці
        with ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(asyncio.run, coro).result()

    # ------------------------------------------------------------------ UC3
    def export_artifact(self, result: AuditResult) -> tuple[str, str]:
        """(назва файлу, вміст .md) артефакту етапу для кнопки завантаження."""
        if not result.exportable:
            raise ValueError("Немає звіту для експорту")
        text = render_audit_markdown(result.final, {"run_id": result.run_id, "model": self.model_name,
                                                    "generated": datetime.now().isoformat(timespec="seconds")})
        title = result.final["report"].get("screen_title") or result.screen_hint or "screen"
        return audit_filename(title), text

    def mark_exported(self, run_id: int) -> None:
        """Викликається, коли користувач справді завантажив артефакт."""
        self.journal.mark_exported(run_id)

    # ------------------------------------------------------------------ UC4
    def save_to_kb(self, result: AuditResult, *, approved: bool, title: str | None = None) -> Path:
        """Людина в циклі: без approved=True нічого не записується."""
        if not approved:
            raise HumanApprovalRequired("Підтвердіть, що ви перевірили звіт, перед записом у базу знань")
        if not result.exportable:
            raise ValueError("Немає звіту для запису")
        body = render_audit_markdown(result.final, {"run_id": result.run_id, "model": self.model_name},
                                     front_matter=False)
        name = title or f"Аудит доступності — {result.final['report'].get('screen_title', 'екран')}"
        path = save_to_inbox(self.vault, name, body, approved=True,
                             source=f"workbench run #{result.run_id}, approved by UX designer")
        rel = path.relative_to(self.vault.resolve()).as_posix() if path.is_relative_to(self.vault.resolve()) else str(path)
        self.journal.mark_saved(result.run_id, rel)
        return path

    def list_kb_audits(self) -> list[str]:
        """Звіти аудиту, вже збережені в Inbox/ сховища."""
        inbox = self.vault / "Inbox"
        return sorted(p.stem for p in inbox.glob("*.md")) if inbox.is_dir() else []

    # ------------------------------------------------------------------ UC5
    def rate_run(self, run_id: int, rating: int, comment: str = "") -> None:
        self.journal.rate(run_id, rating, comment)

    def runs(self, kind: str | None = None) -> list[dict]:
        return self.journal.list_runs(kind=kind)

    def metrics(self) -> Metrics:
        return self.journal.metrics()

    def export_csv(self) -> str:
        return self.journal.to_csv()

    def get_result(self, run_id: int) -> AuditResult | None:
        return self._results.get(run_id)
