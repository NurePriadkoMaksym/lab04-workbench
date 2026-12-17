# lab04-workbench — робоче місце UX-дизайнера: аудит доступності WCAG 2.2

Лабораторна робота № 4, **варіант 10**: етап ЖЦ ПЗ **3 Проєктування**, користувач — **UX-дизайнер**,
артефакт — **звіт аудиту доступності `.md`**, додаткова функція — **завантаження знімка екрана або HTML**.

Робоче місце поєднує базу знань проєкту Tasky (ЛР 2: Obsidian + Chroma) і мультиагентну систему
аудиту WCAG 2.2 (ЛР 3: Google ADK 2.x, 3 аудитори → укладач → рецензент) у вебінтерфейсі Streamlit.

```mermaid
flowchart LR
    UI["Streamlit UI<br/>workbench/ui.py<br/>3 вкладки"] --> S["WorkbenchService<br/>workbench/service.py"]
    S --> A["KbAssistant (UC1)"] --> KB[("kb/ — Chroma + Obsidian")]
    S --> G["Граф ADK app/workflow.py (UC2)"]
    G --> C["kb_context"] --> KB
    S --> E["exporter.py (UC3, UC4 → Inbox/)"]
    S --> J[("journal.py — SQLite (UC5)")]
```

Граф агентів (новий вузол ЛР 4 — `kb_context`):

```mermaid
flowchart TD
    S([START]) --> V[validate_request]
    V -- invalid --> B[build_report]
    V -- valid --> K[kb_context<br/><i>база знань ЛР 2</i>]
    K --> P[perceivable_auditor] & O[operable_auditor] & U[understandable_auditor]
    P & O & U --> J{{audit_join}}
    J --> W[report_writer<br/><i>використовує kb_context</i>]
    W --> C[check_report]
    C -- invalid --> W
    C -- give_up --> B
    C -- valid --> R[report_critic]
    R --> D[decide]
    D -- revise --> W
    D -- approve / stop --> B
```

## Структура

```
app/          мультиагентна система з ЛР 3 + kb_context.py (вузол контексту)
kb/           база знань з ЛР 2 (сховище, фрагменти, ембединги, Chroma, пошук)
workbench/    сервісний шар: service.py, kb_assistant.py, agent_runner.py, journal.py,
              exporter.py, screen_input.py, limits.py, llm.py, config.py; ui.py — інтерфейс
streamlit_app.py   справжній режим
tests/        pytest + AppTest (+ e2e/ Playwright), demo_app.py — демонстраційний режим
scripts/      real_runs.py (справжні запуски), sus.py (підсумки юзабіліті)
samples/      екрани для аудиту: 5 з ЛР 3 і 7 справжніх сторінок TaskyWeb (TSX)
results/      журнал справжніх запусків runs.csv, трасування, експортовані артефакти
usability/    протокол, бланки і спостереження юзабіліті-оцінювання
docs/         REPORT.md (звіт), WORKBENCH-CARD.md (паспорт)
```

## Запуск

```powershell
uv sync
copy .env.example .env      # GEMINI_API_KEY, OBSIDIAN_VAULT, CHROMA_PATH
uv run streamlit run streamlit_app.py
```

Демонстраційний режим (підмінні моделі, демо-база знань, без ключа):

```powershell
$env:PYTHONPATH="."; uv run streamlit run tests/demo_app.py
```

Тести (без звернень до API):

```powershell
uv run pytest -q
uv sync --group e2e; uv run playwright install chromium; uv run pytest tests/e2e -m e2e
```

Справжні запуски і експорт журналу: `uv run python scripts/real_runs.py --questions`.

Docker (сховище й індекс — томами, користувач без root) — див. коментар у `Dockerfile`.
