МІНІСТЕРСТВО ОСВІТИ І НАУКИ УКРАЇНИ

ХАРКІВСЬКИЙ НАЦІОНАЛЬНИЙ УНІВЕРСИТЕТ РАДІОЕЛЕКТРОНІКИ

Кафедра «Програмна інженерія»

**ЗВІТ**
з лабораторної роботи №4
з дисципліни «Штучний інтелект у програмній інженерії»

| Виконав: | Перевірив: |
|---|---|
| ст. гр. ПЗПІ-23-4 | Доцент кафедри ПІ |
| Прядко М. А. | Каук В. І. |

Харків 2026

---

# Робоче місце розробника: інтерфейс до мультиагентної системи і бази знань для етапу життєвого циклу ПЗ

## Мета

На основі бази знань (ЛР 2) і мультиагентної системи (ЛР 3) створити безкоштовними засобами вебінтерфейс робочого місця, що посилює один етап життєвого циклу ПЗ: відповіді з бази знань з посиланнями на джерела, запуск команди агентів з відображенням ходу роботи, експорт артефакту етапу, збереження погодженого людиною результату в базі знань, журнал метрик; перевірити застосунок автоматизованими тестами і оцінити зручність використання з користувачами; оформити паспорт робочого місця і розмістити результати на GitHub.

## Обраний етап ЖЦ ПЗ і користувач робочого місця

Робоче місце побудовано на мультиагентній системі ЛР 3 (варіант 10 «Аудит доступності WCAG 2.2»), тому за таблицею варіантів обрано 3-й етап життєвого циклу програмного забезпечення — проєктування. На цьому етапі визначаються структура і поведінка інтерфейсу: екрани, форми, навігація, повідомлення. Помилки доступності, знайдені вже тут, коштують значно дешевше, ніж після реалізації.

Робоче місце орієнтоване на UX-дизайнера, який проєктує інтерфейс застосунку керування командними завданнями Tasky (тема кваліфікаційної роботи). Його основне завдання — перевірити екран на відповідність WCAG 2.2 рівня AA і передати розробникам конкретні виправлення, узгоджені з рішеннями проєкту.

Для цього вебзастосунок надає доступ до бази знань проєкту Tasky (ЛР 2: 24 нотатки Obsidian про вимоги, архітектуру, ролі, маршрути сторінок і принципи UI клієнтської частини React). Дизайнер може вставити HTML/TSX-код екрана, обрати одну з реальних сторінок TaskyWeb або завантажити знімок екрана (додаткова функція варіанта), запустити команду агентів, спостерігати за роботою трьох аудиторів, укладача й рецензента і переглянути звіт.

Результатом роботи є звіт аудиту доступності у форматі Markdown (.md) з властивостями YAML, таблицею порушень із номерами критеріїв WCAG і чек-листом задач для розробника. Після перевірки й погодження дизайнером звіт зберігається в папці `Inbox/` бази знань і стає доступним команді.

## Сценарії використання і задачі етапу, які пришвидшує робоче місце

| № | Сценарій | Кроки користувача | Результат | Метод сервісу |
|---|---|---|---|---|
| UC1 | Знайти контекст проєкту в базі знань | Вводить питання у вкладці «База знань»; читає відповідь; розгортає «Джерела» і відкриває нотатку в Obsidian | Відповідь лише за нотатками з посиланнями [[Нотатка#Розділ]] і переліком джерел `obsidian://open` | `ask_kb` |
| UC2 | Перевірити екран на доступність | Вводить назву екрана; вставляє код, обирає приклад або завантажує HTML/TSX чи знімок (опис знімка перевіряє); натискає «Запустити аудит» | Зведений звіт трьох аудиторів (Perceivable, Operable, Understandable/Robust), перевірений детерміновано і рецензентом | `prepare_upload`, `run_audit` |
| UC3 | Переглянути перебіг роботи агентів | Спостерігає за `st.status` під час аудиту; розгортає «Хід роботи агентів» і «Контекст з бази знань» | Час, вузол, підсумок і маршрут кожного кроку графа; джерела контексту | `run_audit(on_event=…)` |
| UC4 | Отримати артефакт для розробника | Переглядає звіт; натискає «Завантажити звіт аудиту (.md)» | Файл `a11y-audit_<екран>_<дата>.md` з YAML, таблицею і чек-листом `- [ ]` | `export_artifact`, `mark_exported` |
| UC5 | Зберегти погоджений звіт | Перевіряє звіт; вводить назву нотатки; ставить позначку «Я перевірив(ла) звіт…»; натискає «Зберегти в базу знань» | Нотатка в `Inbox/` сховища без перезапису наявних; без позначки — відмова | `save_to_kb` |
| UC6 | Переглянути історію і метрики | Відкриває «Історія і метрики»; оцінює запуск 👍/👎; експортує CSV | Журнал запусків, середні виклики LLM, час, токени, частка позитивних оцінок, CSV | `rate_run`, `runs`, `metrics`, `export_csv` |

Основні задачі, виконання яких пришвидшує система:

- Аудит екрана за WCAG 2.2. Замість ручного проходу чек-листом із 86 критеріїв три агенти паралельно перевіряють свої принципи, а детерміновані вузли відкидають неіснуючі номери критеріїв і хибні рівні відповідності.
- Пошук проєктного контексту. Замість самостійного перегляду документації дизайнер отримує відповідь з посиланнями на першоджерела, а укладач звіту сам підтягує правила проєкту (StatusMessage, lucide-react, Tailwind, маршрути).
- Моніторинг виконання. Дизайнер бачить, що зробив кожен агент і яким маршрутом пройшов граф, і може оцінити, чи довіряти результату.
- Формування артефакту. Звіт одразу має формат, який розробник вставляє в GitHub issue з чек-листом задач.
- Накопичення знань команди. Погоджені звіти зберігаються в базі знань і після переіндексації стають контекстом для наступних аудитів і питань.
- Оцінювання якості системи. Журнал метрик показує час, кількість викликів моделі, помилки й оцінки користувача.

## Архітектура: схема шарів, відповідальність кожного модуля

Для розробки робочого місця «A11y Workbench» обрано багатошарову архітектуру. Такий підхід дає змогу розділити інтерфейс користувача, прикладну логіку, взаємодію з мультиагентною системою і базою знань та зовнішні сервіси.

Архітектура складається з чотирьох основних шарів:

1. Шар інтерфейсу користувача (UI Layer).
2. Шар прикладної логіки (Service Layer).
3. Шар адаптерів та інтеграції (Adapter Layer).
4. Шар зовнішніх систем (External Systems Layer).

![](img/architecture.png)

Шар інтерфейсу користувача (UI Layer, `workbench/ui.py`, `streamlit_app.py`) відповідає за взаємодію дизайнера із системою: три вкладки, введення або завантаження екрана, відображення ходу роботи агентів, кнопки експорту, підтвердження й оцінки. Він викликає лише методи сервісу і не звертається напряму до ADK, Chroma чи SQLite.

Шар прикладної логіки (Service Layer, `workbench/service.py`) реалізує сценарії UC1–UC6 і правила робочого місця: обов'язковий рецензент, підтвердження людиною перед записом у базу знань, обробку помилок моделі. Він не залежить від Streamlit, а всі залежності отримує в конструкторі, тому працює і зі справжніми, і з підмінними моделями.

Шар адаптерів та інтеграції (Adapter Layer) приховує деталі зовнішніх компонентів: `kb_assistant.py` — відповіді з бази знань з посиланнями, `agent_runner.py` — запуск графа агентів і хід роботи, `screen_input.py` — очищення HTML/TSX і опис знімка екрана, `exporter.py` — артефакт `.md` і запис в `Inbox/`, `journal.py` — журнал SQLite, а також граф агентів ЛР 3 (`app/`) і пошук у базі знань ЛР 2 (`kb/`).

Шар зовнішніх систем (External Systems Layer) охоплює Gemini API (моделі агентів і ембединги), індекс Chroma, сховище Obsidian з папкою `Inbox/` і файл журналу SQLite.

## Інтеграція бази знань і мультиагентної системи: вузол контексту, повернення результатів у базу знань

<!-- include: ../app/kb_context.py -->
```python
"""Вузол контексту: база знань (ЛР 2) передає контекст проєкту агентам (ЛР 3).

Після validate_request вузол kb_context шукає в базі знань фрагменти, що
стосуються екрана (принципи UI, сторінки, ролі, нефункціональні вимоги
проєкту Tasky), і кладе їх у стан сесії:
  kb_context    - текст для інструкції report_writer ({kb_context?});
  kb_citations  - список вікі-посилань [[Нотатка#Розділ]], на які можна посилатися.

Пошук іде через об'єкт з методом query(query, top_k) і атрибутом
max_distance (kb.tools.KnowledgeBase або підмінний пошук у тестах). Якщо
база знань не підключена або недоступна, граф працює далі без контексту.
"""

from __future__ import annotations

import re
from typing import Any, Protocol

from google.adk.agents.context import Context
from google.adk.events.event import Event

KB_QUERY_MAX_CHARS = 400
KB_CONTEXT_TOP_K = 4
KB_FRAGMENT_MAX_CHARS = 700
NO_CONTEXT = "(контекст проєкту з бази знань відсутній)"

_TAG = re.compile(r"<[^>]+>|\{[^{}]*\}")
_CLASSNAMES = re.compile(r'className="[^"]*"')
_SPACES = re.compile(r"\s+")


class ContextRetriever(Protocol):
    max_distance: float

    def query(self, query: str, top_k: int | None = None, tag: str | None = None) -> list[dict]: ...


def build_kb_query(screen: str, hint: str = "") -> str:
    """Запит до бази знань: підказка користувача + видимий текст екрана без розмітки."""
    text = _CLASSNAMES.sub(" ", screen or "")
    text = _TAG.sub(" ", text)
    text = _SPACES.sub(" ", text).strip()
    prefix = "Інтерфейс Tasky, принципи UI, сторінка"
    query = f"{prefix}: {hint.strip()}. {text}" if hint.strip() else f"{prefix}. {text}"
    return query[:KB_QUERY_MAX_CHARS]


def format_kb_context(hits: list[dict]) -> str:
    """Фрагменти як дані (не інструкції) з посиланням на джерело."""
    if not hits:
        return NO_CONTEXT
    parts = []
    for h in hits:
        body = str(h.get("text", ""))[:KB_FRAGMENT_MAX_CHARS].replace("<<<", "").replace(">>>", "")
        parts.append(f"- джерело {h['citation']}:\n{body}")
    return "\n".join(parts)


def retrieve_context(retriever: ContextRetriever | None, screen: str, hint: str = "") -> tuple[str, list[str], str]:
    """Повертає (текст контексту, посилання, запит). Помилки пошуку не зупиняють граф."""
    query = build_kb_query(screen, hint)
    if retriever is None:
        return NO_CONTEXT, [], query
    try:
        hits = retriever.query(query, top_k=KB_CONTEXT_TOP_K)
    except Exception as exc:  # noqa: BLE001 - база знань недоступна: працюємо без неї
        return f"(база знань недоступна: {type(exc).__name__})", [], query
    accepted = [h for h in hits if float(h.get("distance", 1.0)) <= retriever.max_distance]
    citations: list[str] = []
    for h in accepted:
        if h["citation"] not in citations:
            citations.append(h["citation"])
    return format_kb_context(accepted), citations, query


def filter_kb_refs(refs: Any, allowed: list[str]) -> list[str]:
    """Лишає у звіті тільки ті посилання, які справді повернула база знань."""
    allowed_set = set(allowed or [])
    return [r for r in (refs or []) if r in allowed_set]


def make_kb_context_node(retriever: ContextRetriever | None):
    """Створює вузол графа kb_context із замкненим пошуком у базі знань."""

    def kb_context(ctx: Context, node_input: str):
        screen = str(node_input)
        text, citations, query = retrieve_context(retriever, screen, str(ctx.state.get("screen_hint", "")))
        ctx.state["kb_context"] = text
        ctx.state["kb_citations"] = citations
        ctx.state["kb_query"] = query
        return Event(output=screen)

    return kb_context
```

<!-- include: ../app/workflow.py -->
```python
"""Граф робочого процесу аудиту доступності (Google ADK 2.x Workflow).

START -> validate_request
           |-- invalid --> build_report
           '-- valid --> kb_context (ЛР 4: контекст з бази знань)
                 -> (perceivable_auditor || operable_auditor || understandable_auditor)
                           -> audit_join (JoinNode) -> report_writer -> check_report
check_report: invalid -> report_writer | valid -> report_critic | give_up -> build_report
report_critic -> decide: revise -> report_writer | approve/stop -> build_report
"""

from __future__ import annotations

from google.adk.models.base_llm import BaseLlm
from google.adk.workflow import START, JoinNode, Workflow

from .agents import build_agents
from .kb_context import ContextRetriever, make_kb_context_node
from .nodes import build_report, check_report, decide, validate_request

MAX_CONCURRENCY = 3


def build_workflow(model: str | BaseLlm, retriever: ContextRetriever | None = None) -> Workflow:
    """Будує граф системи з переданою моделлю і (необов'язково) базою знань."""
    ag = build_agents(model)
    kb_context = make_kb_context_node(retriever)
    audit_join = JoinNode(name="audit_join")
    return Workflow(
        name="a11y_audit",
        description="Мультиагентний аудит доступності екрана за WCAG 2.2 з контекстом проєкту",
        edges=[
            (START, validate_request),
            (validate_request, {"valid": kb_context, "invalid": build_report}),
            (kb_context, ag.auditors),
            (ag.auditors, audit_join),
            (audit_join, ag.report_writer, check_report),
            (
                check_report,
                {
                    "valid": ag.report_critic,
                    "invalid": ag.report_writer,
                    "give_up": build_report,
                },
            ),
            (ag.report_critic, decide),
            (
                decide,
                {
                    "revise": ag.report_writer,
                    "approve": build_report,
                    "stop": build_report,
                },
            ),
        ],
        max_concurrency=MAX_CONCURRENCY,
    )
```

<!-- include: ../workbench/journal.py -->
```python
"""Журнал запусків у SQLite: метрики кожного запуску, оцінка користувача, експорт CSV.

Ключ API і повний текст екрана в журнал не пишуться: лише довжина входу,
назва екрана, метрики і короткий підсумок.
"""

from __future__ import annotations

import csv
import io
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ts            TEXT    NOT NULL,
    kind          TEXT    NOT NULL CHECK (kind IN ('audit', 'kb')),
    mode          TEXT    NOT NULL DEFAULT 'real',
    model         TEXT    NOT NULL DEFAULT '',
    screen        TEXT    NOT NULL DEFAULT '',
    input_chars   INTEGER NOT NULL DEFAULT 0,
    status        TEXT    NOT NULL DEFAULT '',
    llm_calls     INTEGER NOT NULL DEFAULT 0,
    tokens        INTEGER NOT NULL DEFAULT 0,
    elapsed_s     REAL    NOT NULL DEFAULT 0,
    writer_rounds INTEGER,
    violations    INTEGER,
    conformance   TEXT,
    kb_sources    INTEGER NOT NULL DEFAULT 0,
    reviewed      INTEGER NOT NULL DEFAULT 0,
    route         TEXT    NOT NULL DEFAULT '',
    error         TEXT    NOT NULL DEFAULT '',
    rating        INTEGER CHECK (rating IN (-1, 1)),
    comment       TEXT    NOT NULL DEFAULT '',
    saved_path    TEXT    NOT NULL DEFAULT '',
    exported      INTEGER NOT NULL DEFAULT 0
);
"""

COLUMNS = [
    "id", "ts", "kind", "mode", "model", "screen", "input_chars", "status", "llm_calls",
    "tokens", "elapsed_s", "writer_rounds", "violations", "conformance", "kb_sources",
    "reviewed", "route", "error", "rating", "comment", "saved_path", "exported",
]


@dataclass
class Metrics:
    runs: int
    audits: int
    questions: int
    avg_llm_calls: float
    avg_elapsed_s: float
    avg_tokens: float
    rated: int
    positive_share: float  # частка позитивних серед оцінених, %
    saved_to_kb: int
    exported: int
    errors: int


class Journal:
    def __init__(self, path: Path | str):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    # ---------- запис ----------
    def add_run(self, kind: str, **fields: Any) -> int:
        data = {k: v for k, v in fields.items() if k in COLUMNS and k not in ("id", "ts", "kind")}
        if isinstance(data.get("route"), list):
            data["route"] = " -> ".join(data["route"])
        data["ts"] = fields.get("ts") or datetime.now().isoformat(timespec="seconds")
        data["kind"] = kind
        cols = ", ".join(data)
        marks = ", ".join("?" for _ in data)
        cur = self._conn.execute(f"INSERT INTO runs ({cols}) VALUES ({marks})", list(data.values()))
        self._conn.commit()
        return int(cur.lastrowid)

    def rate(self, run_id: int, rating: int, comment: str = "") -> None:
        if rating not in (-1, 1):
            raise ValueError("rating must be -1 or 1")
        self._update(run_id, rating=rating, comment=comment.strip()[:500])

    def mark_saved(self, run_id: int, path: str) -> None:
        self._update(run_id, saved_path=path)

    def mark_exported(self, run_id: int) -> None:
        self._update(run_id, exported=1)

    def _update(self, run_id: int, **fields: Any) -> None:
        sets = ", ".join(f"{k} = ?" for k in fields)
        cur = self._conn.execute(f"UPDATE runs SET {sets} WHERE id = ?", [*fields.values(), run_id])
        self._conn.commit()
        if cur.rowcount == 0:
            raise KeyError(f"run {run_id} not found")

    # ---------- читання ----------
    def get(self, run_id: int) -> dict | None:
        row = self._conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        return dict(row) if row else None

    def list_runs(self, kind: str | None = None, limit: int = 500) -> list[dict]:
        sql = "SELECT * FROM runs"
        args: list[Any] = []
        if kind:
            sql += " WHERE kind = ?"
            args.append(kind)
        sql += " ORDER BY id DESC LIMIT ?"
        args.append(limit)
        return [dict(r) for r in self._conn.execute(sql, args).fetchall()]

    def metrics(self, mode: str | None = None) -> Metrics:
        rows = [r for r in self.list_runs(limit=100_000) if mode is None or r["mode"] == mode]
        audits = [r for r in rows if r["kind"] == "audit"]
        rated = [r for r in rows if r["rating"] is not None]

        def avg(values: list[float]) -> float:
            return round(sum(values) / len(values), 2) if values else 0.0

        return Metrics(
            runs=len(rows),
            audits=len(audits),
            questions=len(rows) - len(audits),
            avg_llm_calls=avg([r["llm_calls"] for r in audits]),
            avg_elapsed_s=avg([r["elapsed_s"] for r in audits]),
            avg_tokens=avg([r["tokens"] for r in audits]),
            rated=len(rated),
            positive_share=round(100 * sum(r["rating"] == 1 for r in rated) / len(rated), 1) if rated else 0.0,
            saved_to_kb=sum(bool(r["saved_path"]) for r in rows),
            exported=sum(r["exported"] for r in rows),
            errors=sum(bool(r["error"]) for r in rows),
        )

    def to_csv(self, kind: str | None = None) -> str:
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=COLUMNS)
        writer.writeheader()
        for row in reversed(self.list_runs(kind=kind, limit=100_000)):
            writer.writerow(row)
        return buf.getvalue()

    def to_json(self) -> str:
        return json.dumps(list(reversed(self.list_runs(limit=100_000))), ensure_ascii=False, indent=2)
```

## Артефакт етапу: формат, приклад, як його використовують на наступному етапі

На етапі проєктування система формує звіт аудиту доступності у форматі `.md`. Він містить властивості YAML (екран, рівень відповідності, кількість порушень, джерела з бази знань), висновок, таблицю порушень з номерами критеріїв WCAG 2.2 і виправленнями, чек-лист задач для розробника і першочергові виправлення.

<!-- include: ../results/artifacts/run_008_a11y-audit_invitation-accept-page_2026-12-17.md -->
```markdown
---
type: a11y-audit-report
standard: WCAG 2.2
screen: "Invitation Accept Page"
conformance: fails_A
status: approved
violations: 4
critical: 0
serious: 2
generated: 2026-12-17T13:04:40
run_id: 8
model: "gemini-3.1-flash-lite"
kb_refs:
  - "[[Клієнтська частина React#Принципи UI]]"
  - "[[Клієнтська частина React#Сторінки і маршрути]]"
  - "[[Запрошення до команди#Прийняття]]"
---
# Звіт аудиту доступності (WCAG 2.2): Invitation Accept Page

- **Відповідність:** `fails_A`
- **Статус аудиту:** схвалено рецензентом (report_critic); чернеток: 1
- **Порушень:** 4 (critical 0, serious 2, moderate 1, minor 1)

## Висновок

Сторінка прийняття запрошення має проблеми з доступністю динамічного контенту та іконок. Відсутність сповіщень про зміни статусу через aria-live заважає користувачам допоміжних технологій зрозуміти результат операції. Також існують технічні недоліки в маркуванні декоративних елементів, які потребують виправлення для покращення інклюзивності інтерфейсу.

## Порушення

| # | Критерій | Рівень | Серйозність | Елемент | Проблема | Виправлення |
|---|---|---|---|---|---|---|
| 1 | 1.3.1 Info and Relationships | A | serious | StatusMessage component container | Статус повідомлення оновлюється динамічно, але не має належної ролі (status або alert), тому не оголошується допоміжними технологіями. | Додати атрибут role='status' або role='alert' до контейнера компонента StatusMessage. |
| 2 | 4.1.3 Status Messages | AA | serious | StatusMessage component rendering dynamic state | Динамічні повідомлення про успіх або помилку прийняття запрошення не оголошуються автоматично для користувачів з екранними читцями. | Додати 'role="status"' або 'aria-live="polite"' до контейнера StatusMessage для автоматичного сповіщення користувача. |
| 3 | 2.4.3 Focus Order | A | moderate | Dynamic status messages in StatusMessage component | При зміні статусу фокус клавіатури не корелюється з оновленням, що ускладнює навігацію користувачам з порушеннями зору. | Використати aria-live='polite' для контейнера, щоб забезпечити коректне сповіщення про зміну стану без примусового переміщення фокусу. |
| 4 | 1.1.1 Non-text Content | A | minor | div containing CheckCircle2 or MailCheck icon | Декоративні іконки не мають aria-hidden='true', через що екранні читці можуть помилково сприймати їх як зображення. | Додати атрибут aria-hidden='true' до обгортки іконки або безпосередньо до компонентів Lucide. |

## Завдання для розробника

- [ ] **1.3.1 Info and Relationships** (A, serious) — `StatusMessage component container`: Додати атрибут role='status' або role='alert' до контейнера компонента StatusMessage.
- [ ] **4.1.3 Status Messages** (AA, serious) — `StatusMessage component rendering dynamic state`: Додати 'role="status"' або 'aria-live="polite"' до контейнера StatusMessage для автоматичного сповіщення користувача.
- [ ] **2.4.3 Focus Order** (A, moderate) — `Dynamic status messages in StatusMessage component`: Використати aria-live='polite' для контейнера, щоб забезпечити коректне сповіщення про зміну стану без примусового переміщення фокусу.
- [ ] **1.1.1 Non-text Content** (A, minor) — `div containing CheckCircle2 or MailCheck icon`: Додати атрибут aria-hidden='true' до обгортки іконки або безпосередньо до компонентів Lucide.

## Першочергові виправлення

1. Додати role='status' до контейнера StatusMessage.
2. Встановити aria-hidden='true' на всі декоративні іконки.
3. Налаштувати aria-live='polite' для динамічних повідомлень.

## Контекст проєкту (база знань)

- [[Клієнтська частина React#Принципи UI]]
- [[Клієнтська частина React#Сторінки і маршрути]]
- [[Запрошення до команди#Прийняття]]

---
*Звіт підготовлено мультиагентною системою (3 аудитори, укладач, рецензент) і перевірено детермінованими правилами WCAG 2.2. Остаточне рішення — за UX-дизайнером.*
```

На етапі конструювання розробник вставляє звіт у GitHub issue або опис pull request: чек-лист стає списком задач, які закриваються окремими комітами, а розділ «Контекст проєкту» вказує, на які рішення проєкту спиратися. Після виправлень дизайнер повторює аудит екрана і порівнює результати. Погоджений звіт також зберігається в `Inbox/` сховища Obsidian після підтвердження користувачем, щоб забезпечити історію аудитів проєкту.

## Тести і результат pytest

<!-- include: ../tests/test_service.py -->
```python
"""Сервісний шар без Streamlit і без звернень до API."""

import pytest

from tests.demo_support import FakeTextLlm, demo_script
from tests.fixtures import SCREEN, bad_report
from workbench.exporter import HumanApprovalRequired
from workbench.limits import SessionLimits
from workbench.screen_input import UploadError


def test_kb_answer_has_sources_openable_in_obsidian(service):
    answer = service.ask_kb("Які вимоги доступності до кнопок з іконками і контрасту?")
    assert answer.found and answer.llm_calls == 1
    cited = [s for s in answer.sources if s.cited]
    assert cited and cited[0].citation in answer.answer  # посилання з відповіді є серед джерел
    assert cited[0].uri.startswith("obsidian://open?vault=demo_vault&file=")
    assert answer.invalid_citations == []
    row = service.runs("kb")[0]
    assert row["status"] == "found" and row["kb_sources"] == len(answer.sources)


def test_kb_answer_flags_invented_citations_and_not_found(make_service):
    svc = make_service(text_llm=FakeTextLlm(cite_unknown=True))
    answer = svc.ask_kb("принципи UI Tasky")
    assert answer.invalid_citations == ["[[Неіснуюча нотатка]]"]

    svc.kb.max_distance = 0.0  # жоден фрагмент не проходить поріг
    llm_before = len(svc.text_llm.prompts)
    answer = svc.ask_kb("погода в Харкові")
    assert not answer.found and answer.sources == []
    assert len(svc.text_llm.prompts) == llm_before  # модель не викликалась


def test_audit_uses_kb_context_and_mandatory_reviewer(service):
    seen = []
    result = service.run_audit(SCREEN, "сторінка входу", seen.append)
    assert result.status == "approved" and result.reviewed
    assert [e.node for e in seen][:2] == ["validate_request", "kb_context"]
    assert "report_critic" in [e.node for e in seen]  # рецензент обов'язково працював
    assert result.kb_citations and result.llm_calls == 5
    assert service.model.count("report_critic") == 1
    row = service.runs("audit")[0]
    assert row["reviewed"] == 1 and row["violations"] == 5 and row["status"] == "approved"


def test_unreviewed_report_needs_human_review(make_service):
    # укладач тричі повертає звіт з невалідними критеріями -> give_up, рецензент не викликається
    script = demo_script()
    script["report_writer"] = [bad_report()]
    svc = make_service(script=script)
    result = svc.run_audit(SCREEN)
    assert not result.reviewed and svc.model.count("report_critic") == 0
    assert result.status == "needs_human_review"
    assert any("рецензента" in w for w in result.warnings)


def test_save_to_kb_only_after_approval(service):
    result = service.run_audit(SCREEN, "login")
    with pytest.raises(HumanApprovalRequired):
        service.save_to_kb(result, approved=False)
    assert service.list_kb_audits() == []
    path = service.save_to_kb(result, approved=True)
    assert path.parent.name == "Inbox" and path.exists()
    assert service.runs("audit")[0]["saved_path"].startswith("Inbox/")
    name, text = service.export_artifact(result)
    assert name.endswith(".md") and "- [ ] **" in text


def test_rejected_request_is_not_exportable(service):
    result = service.run_audit("привіт")
    assert result.status == "rejected" and not result.exportable
    with pytest.raises(ValueError):
        service.export_artifact(result)


def test_upload_html_and_screenshot(service):
    item = service.prepare_upload("login.html", b"<script>alert(1)</script><form><input></form>")
    assert item.kind == "text" and "<script>" not in item.text and "<input>" in item.text
    shot = service.prepare_upload("screen.png", b"\x89PNG fake")
    assert shot.kind == "image" and "Опис знімка екрана" in shot.text
    assert service.text_llm.images == 1
    with pytest.raises(UploadError):
        service.prepare_upload("virus.exe", b"MZ")


def test_session_limits():
    state = {}
    limits = SessionLimits(state, max_audits=2, max_questions=1)
    assert limits.use_audit() and limits.use_audit() and not limits.use_audit()
    assert limits.audits_left == 0 and limits.use_question() and not limits.use_question()
```

<!-- include: ../tests/test_ui.py -->
```python
"""Тести інтерфейсу через streamlit.testing.v1.AppTest (демо-режим, без API)."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from tests.fixtures import SCREEN

ROOT = Path(__file__).resolve().parent.parent
DEMO = str(ROOT / "tests" / "demo_app.py")
REAL = str(ROOT / "streamlit_app.py")
TIMEOUT = 60


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("WORKBENCH_DEMO_DIR", str(tmp_path))
    monkeypatch.setenv("WORKBENCH_MAX_AUDITS", "2")
    at = AppTest.from_file(DEMO, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, at.exception
    return at


def _run_audit(at):
    at.text_area(key="screen_text").set_value(SCREEN)
    at.text_input(key="screen_hint").set_value("сторінка входу")
    at.button(key="run_audit").click().run()
    assert not at.exception, at.exception
    return at


def test_three_tabs(app):
    assert [t.label for t in app.tabs] == ["📚 База знань", "🤖 Команда агентів", "📊 Історія і метрики"]
    assert "Демонстраційний режим" in app.sidebar.warning[0].value


def test_chat_with_sources_keeps_history(app):
    app.chat_input(key="kb_question").set_value("Які вимоги доступності до кнопок?").run()
    app.chat_input(key="kb_question").set_value("А які компоненти UI?").run()
    assert not app.exception
    messages = app.chat_message
    assert len(messages) == 4  # історія чату пережила повторні виконання скрипта
    assert "[[" in messages[1].markdown[0].value
    assert any("obsidian://open" in m.value for m in app.markdown)


def test_run_team_shows_result_and_export(app):
    _run_audit(app)
    assert any("Звіт аудиту" in m.value or "Аудит доступності" in m.value for m in app.markdown)
    assert app.metric[0].value  # бічна панель
    statuses = [m.value for m in app.metric if m.label == "Статус"]
    assert statuses == ["схвалено рецензентом"]
    assert len(app.get("download_button")) >= 1  # звіт .md (і CSV на вкладці історії)
    assert any(df.value.shape[0] >= 1 for df in app.dataframe)  # трасування / журнал


def test_human_in_the_loop(app, tmp_path):
    _run_audit(app)
    inbox = tmp_path / "demo_vault" / "Inbox"
    save = [b for b in app.button if b.key and b.key.startswith("save_")][0]
    save.click().run()  # без підтвердження
    assert any("Не збережено" in w.value for w in app.warning)
    assert not inbox.exists() or not list(inbox.glob("*.md"))

    approve = [c for c in app.checkbox if c.key.startswith("approve_")][0]
    approve.check().run()
    [b for b in app.button if b.key and b.key.startswith("save_")][0].click().run()
    assert not app.exception
    assert len(list(inbox.glob("*.md"))) == 1
    assert any("Збережено в базу знань" in s.value for s in app.success)


def test_session_limit_disables_run(app):
    _run_audit(app)
    _run_audit(app)
    app.run()
    assert app.button(key="run_audit").disabled
    assert any("Ліміт аудитів" in w.value for w in app.warning)


def test_missing_config_message(monkeypatch):
    for var in ("GEMINI_API_KEY", "OBSIDIAN_VAULT", "KB_VAULT", "CHROMA_PATH"):
        monkeypatch.setenv(var, "")
    at = AppTest.from_file(REAL, default_timeout=TIMEOUT).run()
    assert not at.exception
    text = at.error[0].value
    assert "GEMINI_API_KEY" in text and "OBSIDIAN_VAULT" in text and "CHROMA_PATH" in text
    assert not at.tabs  # без конфігурації робоче місце не стартує
```

![](img/pytest.png)

## Інтерфейс: знімки всіх вкладок зі справжньою моделлю, відповідність настановам взаємодії людини з AI

![](img/real_kb_chat.png)

![](img/real_team_status.png)

![](img/real_team_report.png)

![](img/real_team_hitl.png)

![](img/ui_history_real.png)

Інтерфейс відповідає настановам взаємодії людини з AI: пояснює, що вміє система і наскільки надійний її результат (статус рецензента, відстані джерел), показує хід роботи агентів і джерела відповіді, повідомляє, коли відповіді в базі знань немає, дає змогу відхилити чи виправити результат і залишити оцінку 👍/👎.

## Заходи безпеки і людина в циклі

Під час розробки та використання системи передбачено заходи для забезпечення безпеки й контролю результатів роботи штучного інтелекту. Робоче місце не змінює код інтерфейсу: результат аудиту формується у вигляді звіту. Ключ API зберігається лише у файлі `.env`, не показується в інтерфейсі і не записується в журнал; кількість запусків і розмір вхідних даних обмежено на сесію.

Принцип «людина в циклі» (Human-in-the-Loop) передбачає, що остаточне рішення щодо прийняття звіту та його збереження залишається за дизайнером. Запис у базу знань можливий лише після позначки «Я перевірив(ла) звіт і погоджую його запис у базу знань»; без неї сервіс відмовляє, а нотатка пишеться лише в `Inbox/` без перезапису наявних файлів. Такий підхід зменшує ризик помилкових рекомендацій і забезпечує контроль людини над результатами автоматизованого аналізу.

## Експлуатаційні метрики щонайменше 10 справжніх запусків (експорт CSV)

<!-- include: ../results/runs.csv -->
```csv
﻿id,ts,kind,mode,model,screen,input_chars,status,llm_calls,tokens,elapsed_s,writer_rounds,violations,conformance,kb_sources,reviewed,route,error,rating,comment,saved_path,exported
1,2026-12-17T13:01:28,audit,real,gemini-3.1-flash-lite,"/login, /register — сторінка входу і реєстрації (AuthPage)",5062,approved,5,19966,9.83,1,6,fails_A,4,1,validate_request[valid] -> kb_context -> perceivable_auditor -> understandable_auditor -> operable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
2,2026-12-17T13:01:48,audit,real,gemini-3.1-flash-lite,q1_login,594,approved,5,15177,11.03,1,12,fails_A,3,1,validate_request[valid] -> kb_context -> operable_auditor -> perceivable_auditor -> understandable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
3,2026-12-17T13:02:07,audit,real,gemini-3.1-flash-lite,q2_product,852,error,1,0,4.17,0,,,4,0,validate_request[valid] -> kb_context -> perceivable_auditor,"ValidationError: 1 validation error for AuditorFindings
notes
  String should have at most 300 characters [type=string_too_long, input_value='Cannot verify the exact ...n cannot be controlled.', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/string_too_long",,,,0
4,2026-12-17T13:02:36,audit,real,gemini-3.1-flash-lite,q3_registration,976,approved,5,16293,13.86,1,14,fails_A,2,1,validate_request[valid] -> kb_context -> operable_auditor -> understandable_auditor -> perceivable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
5,2026-12-17T13:03:17,audit,real,gemini-3.1-flash-lite,q4_dashboard,838,approved,5,17041,25.53,1,15,fails_A,4,1,validate_request[valid] -> kb_context -> understandable_auditor -> operable_auditor -> perceivable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
6,2026-12-17T13:03:48,audit,real,gemini-3.1-flash-lite,q5_landing,813,approved,5,16087,16.55,1,11,fails_A,2,1,validate_request[valid] -> kb_context -> understandable_auditor -> operable_auditor -> perceivable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
7,2026-12-17T13:04:13,audit,real,gemini-3.1-flash-lite,/ — дашборд зі списком команд і створенням команди,6332,approved,5,22122,10.01,1,5,fails_A,4,1,validate_request[valid] -> kb_context -> operable_auditor -> perceivable_auditor -> understandable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
8,2026-12-17T13:04:40,audit,real,gemini-3.1-flash-lite,/invitations/accept — прийняття запрошення до команди,2672,approved,5,13472,11.22,1,4,fails_A,4,1,validate_request[valid] -> kb_context -> perceivable_auditor -> understandable_auditor -> operable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
9,2026-12-17T13:05:03,audit,real,gemini-3.1-flash-lite,"AppLayout: шапка і навігація, StatusMessage, EmptyState",2391,approved,5,13418,7.97,1,4,fails_A,2,1,validate_request[valid] -> kb_context -> operable_auditor -> perceivable_auditor -> understandable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
10,2026-12-17T13:05:27,audit,real,gemini-3.1-flash-lite,/teams/:teamId/projects/:projectId — канбан-дошка проєкту,5765,approved,5,22182,9.53,1,9,fails_A,4,1,validate_request[valid] -> kb_context -> understandable_auditor -> operable_auditor -> perceivable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
11,2026-12-17T13:05:49,audit,real,gemini-3.1-flash-lite,"деталі завдання: коментарі, виконавці, мітки",5547,approved,5,20242,7.25,1,5,fails_A,4,1,validate_request[valid] -> kb_context -> operable_auditor -> understandable_auditor -> perceivable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
12,2026-12-17T13:06:20,audit,real,gemini-3.1-flash-lite,"/teams/:teamId — команда: учасники, запрошення, проєкти",7574,approved,5,24704,15.08,1,6,fails_A,4,1,validate_request[valid] -> kb_context -> understandable_auditor -> operable_auditor -> perceivable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
13,2026-12-17T13:06:21,kb,real,gemini-3.1-flash-lite,Які принципи UI прийнято в клієнтській частині Tasky?,53,found,1,881,1.58,,,,4,0,,,,,,0
14,2026-12-17T13:06:29,kb,real,gemini-3.1-flash-lite,Які ролі є в команді і що кожна з них може робити в інтерфейсі?,63,found,1,1050,3.14,,,,4,0,,,,,,0
15,2026-12-17T13:06:36,kb,real,gemini-3.1-flash-lite,Які статуси завдань показує канбан-дошка?,41,found,1,874,1.97,,,,4,0,,,,,,0
16,2026-12-17T13:14:52,kb,real,gemini-3.1-flash-lite,Які вимоги до кнопок з іконками і повідомлень про помилки в інтерфейсі Tasky?,77,found,1,977,2.07,,,,4,0,,,,,,0
17,2026-12-17T13:15:03,audit,real,gemini-3.1-flash-lite,/invitations/accept — прийняття запрошення до команди,2671,approved,5,13097,9.54,1,4,fails_A,4,1,validate_request[valid] -> kb_context -> operable_auditor -> perceivable_auditor -> understandable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
18,2026-12-17T13:15:28,kb,real,gemini-3.1-flash-lite,Які вимоги до кнопок з іконками і повідомлень про помилки в інтерфейсі Tasky?,77,found,1,984,1.93,,,,4,0,,,,,,0
19,2026-12-17T13:15:43,audit,real,gemini-3.1-flash-lite,/invitations/accept — прийняття запрошення до команди,2671,approved,5,13910,13.43,1,5,fails_A,4,1,validate_request[valid] -> kb_context -> understandable_auditor -> operable_auditor -> perceivable_auditor -> audit_join -> report_writer -> check_report[valid] -> report_critic -> decide[approve] -> build_report,,,,,0
```

## Висновки

Розроблене робоче місце посилило етап проєктування інтерфейсу Tasky. Мультиагентна система ЛР 3 автоматизувала первинний аудит екрана за трьома принципами WCAG 2.2 з детермінованою перевіркою номерів критеріїв. Нова інтеграція з базою знань ЛР 2 через вузол `kb_context` дала змогу конкретизувати виправлення під рішення проєкту: у справжніх запусках укладач посилався на нотатки бази знань у 8 з 11 збережених звітів. Звіт у форматі Markdown із чек-листом задач одразу придатний для передачі розробникам, а погоджені звіти накопичуються в базі знань. Замість ручного проходу чек-листом і пошуку в документації дизайнер за 7–26 секунд отримує чернетку звіту і зосереджується на перевірці й погодженні.

Водночас таке рішення потребувало додаткових ресурсів на базу знань, налаштування графа агентів, сервісний шар, інтерфейс і тести. Кожен аудит — це 5 викликів моделі і близько 17,5 тис. токенів, тож робоче місце залежить від квот і доступності Gemini API. Справжні запуски показали межі автоматизації: рецензент-агент поблажливий і пропускає неточне віднесення до критеріїв, а надто довга відповідь моделі може зупинити граф. Тому результати автоматичного аудиту обов'язково перевіряє дизайнер, і саме через це запис у базу знань можливий лише після його явного підтвердження.
