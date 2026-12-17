"""Інтерфейс Streamlit робочого місця UX-дизайнера (три вкладки).

Модель виконання Streamlit: скрипт виконується згори донизу при кожній дії
користувача. Тому:
  * сервіс (модель, Chroma, SQLite) створюється один раз через
    @st.cache_resource у streamlit_app.py / tests/demo_app.py і передається сюди;
  * історія чату, останній результат аудиту і лічильники лімітів зберігаються
    в st.session_state і переживають повторні виконання скрипта;
  * інтерфейс викликає ЛИШЕ методи WorkbenchService.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from .exporter import HumanApprovalRequired
from .limits import SessionLimits
from .screen_input import UPLOAD_TYPES, UploadError
from .service import AuditResult, WorkbenchService

APP_TITLE = "Робоче місце UX-дизайнера: аудит доступності WCAG 2.2"
SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"
STATUS_TEXT = {
    "approved": "схвалено рецензентом",
    "max_rounds": "ліміт доопрацювань",
    "needs_human_review": "потребує перевірки людиною",
    "rejected": "запит відхилено",
    "error": "помилка",
}


def render_config_error(problems: list[str]) -> None:
    st.title(APP_TITLE)
    st.error("Робоче місце не налаштовано:\n\n" + "\n".join(f"- {p}" for p in problems))
    st.info(
        "Скопіюйте `.env.example` у `.env` і заповніть змінні "
        "(GEMINI_API_KEY, OBSIDIAN_VAULT, CHROMA_PATH). Для знайомства без ключа "
        "запустіть демонстраційний режим: `PYTHONPATH=. uv run streamlit run tests/demo_app.py`."
    )


def render(service: WorkbenchService, *, max_audits: int, max_questions: int, demo: bool = False) -> None:
    st.title(APP_TITLE)
    limits = SessionLimits(st.session_state, max_audits, max_questions)
    st.session_state.setdefault("chat", [])
    st.session_state.setdefault("results", {})
    tab_kb, tab_team, tab_history = st.tabs(["📚 База знань", "🤖 Команда агентів", "📊 Історія і метрики"])
    with tab_kb:
        _tab_kb(service, limits)
    with tab_team:
        _tab_team(service, limits)
    with tab_history:
        _tab_history(service)
    # Бічна панель рендериться ПІСЛЯ вкладок, щоб лічильники лімітів і список
    # аудитів у базі знань враховували дію поточного виконання скрипта.
    _sidebar(service, limits, demo)


# ---------------------------------------------------------------- бічна панель
def _sidebar(service: WorkbenchService, limits: SessionLimits, demo: bool) -> None:
    with st.sidebar:
        if demo:
            st.warning("Демонстраційний режим: підмінні моделі, демо-база знань")
        st.caption(f"Етап ЖЦ: 3 Проєктування · Користувач: UX-дизайнер · Модель: `{service.model_name}`")
        st.metric("Аудитів залишилось у сесії", f"{limits.audits_left} / {limits.max_audits}")
        st.metric("Питань до бази знань залишилось", f"{limits.questions_left} / {limits.max_questions}")
        audits = service.list_kb_audits()
        with st.expander(f"Аудити в базі знань (Inbox/): {len(audits)}"):
            for name in audits:
                st.write(f"- [[{name}]]")
            if not audits:
                st.caption("Ще немає збережених аудитів")


# ---------------------------------------------------------------- вкладка 1
def _tab_kb(service: WorkbenchService, limits: SessionLimits) -> None:
    st.subheader("Питання до бази знань проєкту")
    st.caption("Відповіді лише з нотаток сховища Obsidian; кожне джерело відкривається в Obsidian.")
    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                _sources(msg["sources"])
    question = st.chat_input("Наприклад: які принципи UI прийнято в Tasky?", key="kb_question",
                             disabled=limits.questions_left == 0)
    if limits.questions_left == 0:
        st.warning("Ліміт питань на сесію вичерпано. Оновіть сторінку пізніше.")
    if question:
        if not limits.use_question():
            st.warning("Ліміт питань на сесію вичерпано.")
            return
        history = [(m["role"], m["content"]) for m in st.session_state.chat]
        st.session_state.chat.append({"role": "user", "content": question})
        try:
            with st.spinner("Пошук у базі знань…"):
                answer = service.ask_kb(question, history)
        except Exception as exc:  # noqa: BLE001
            st.session_state.chat.append({"role": "assistant", "content": f"⚠️ Помилка: {exc}"})
        else:
            content = answer.answer
            if answer.invalid_citations:
                content += "\n\n⚠️ Посилання без джерела в базі знань: " + ", ".join(
                    f"`{c}`" for c in answer.invalid_citations)
            st.session_state.chat.append({
                "role": "assistant", "content": content,
                "sources": [s.__dict__ for s in answer.sources],
            })
        st.rerun()


def _sources(sources: list[dict]) -> None:
    with st.expander(f"Джерела ({len(sources)})", expanded=False):
        for s in sources:
            mark = "✅" if s.get("cited") else "▫️"
            st.markdown(
                f"{mark} <a href=\"{s['uri']}\">{s['citation']}</a> · відстань {s['distance']}",
                unsafe_allow_html=True,
            )
            st.caption(s["snippet"][:200] + ("…" if len(s["snippet"]) > 200 else ""))


# ---------------------------------------------------------------- вкладка 2
def _load_sample() -> None:
    name = st.session_state.get("sample_name")
    if name:
        st.session_state["screen_text"] = (SAMPLES_DIR / name).read_text(encoding="utf-8")
        st.session_state["screen_hint"] = Path(name).stem


def _tab_team(service: WorkbenchService, limits: SessionLimits) -> None:
    st.subheader("Аудит екрана командою агентів")
    st.session_state.setdefault("screen_text", "")
    upload = st.file_uploader(
        "Завантажити HTML/код екрана або знімок екрана", type=UPLOAD_TYPES, key="upload",
        help="HTML, TSX/JSX, Vue, TXT — як текст; PNG/JPEG/WEBP — модель опише знімок, а ви перевірите опис.",
    )
    if upload is not None:
        _handle_upload(service, upload)

    col1, col2 = st.columns([2, 1])
    with col1:
        st.text_input("Назва екрана або маршрут (для пошуку контексту в базі знань)", key="screen_hint",
                      placeholder="наприклад /login — сторінка входу")
    with col2:
        samples = sorted(p.name for p in SAMPLES_DIR.glob("*") if p.is_file()) if SAMPLES_DIR.is_dir() else []
        st.selectbox("Приклад екрана", [""] + samples, key="sample_name", on_change=_load_sample)

    st.text_area("HTML, код або текстовий опис екрана", key="screen_text", height=220)
    run = st.button("▶ Запустити аудит", type="primary", disabled=limits.audits_left == 0, key="run_audit")
    quota = st.empty()  # заповнюється після запуску, щоб показати актуальний залишок
    if run:
        text = st.session_state.get("screen_text", "").strip()
        if not text:
            st.warning("Вставте HTML, код або опис екрана.")
        elif limits.use_audit():
            _run_audit(service, text, st.session_state.get("screen_hint", ""))
    if limits.audits_left == 0:
        quota.warning("Ліміт аудитів на сесію вичерпано.")
    else:
        quota.caption(f"Залишилось аудитів у сесії: {limits.audits_left} з {limits.max_audits}")

    result = st.session_state.results.get(st.session_state.get("last_run_id"))
    if result is not None:
        _show_result(service, result)


def _handle_upload(service: WorkbenchService, upload) -> None:
    marker = f"{upload.name}:{upload.size}"
    if st.session_state.get("upload_marker") == marker:
        return
    is_image = upload.name.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
    if is_image:
        st.image(upload, caption=upload.name, width=360)
        if not st.button("Описати знімок моделлю", key="describe"):
            return
    try:
        with st.spinner("Обробка файлу…"):
            item = service.prepare_upload(upload.name, upload.getvalue())
    except UploadError as exc:
        st.error(str(exc))
        return
    st.session_state["screen_text"] = item.text
    st.session_state["upload_marker"] = marker
    if not st.session_state.get("screen_hint"):
        st.session_state["screen_hint"] = Path(upload.name).stem
    if item.truncated:
        st.warning("Файл обрізано до 12 000 символів.")
    if is_image:
        st.info("Перевірте і за потреби виправте опис знімка перед запуском аудиту.")
    st.rerun()


def _run_audit(service: WorkbenchService, text: str, hint: str) -> None:
    with st.status("Команда агентів працює…", expanded=True) as status:
        def on_event(ev) -> None:
            route = f" → `{ev.route}`" if ev.route else ""
            model = " 🧠" if ev.model_call else ""
            st.write(f"`{ev.t:>5.1f} с` **{ev.label}**{model} — {ev.detail}{route}")

        result = service.run_audit(text, hint, on_event)
        state = "error" if result.status in ("error", "rejected") else "complete"
        status.update(label=f"Готово: {STATUS_TEXT.get(result.status, result.status)} · "
                            f"{result.llm_calls} викликів LLM · {result.elapsed_s} с",
                      state=state, expanded=False)
    st.session_state.results[result.run_id] = result
    st.session_state["last_run_id"] = result.run_id


def _show_result(service: WorkbenchService, result: AuditResult) -> None:
    st.divider()
    report = result.final.get("report") or {}
    c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
    c1.metric("Статус", STATUS_TEXT.get(result.status, result.status))
    c2.metric("Порушень", len(report.get("violations", [])) if report else "—")
    c3.metric("Викликів LLM", result.llm_calls)
    c4.metric("Час, с", result.elapsed_s)
    for w in result.warnings:
        st.warning(w)
    if result.status == "rejected":
        st.error("Запит відхилено:\n\n" + "\n".join(f"- {r}" for r in result.final.get("reasons", [])))
    with st.expander("Хід роботи агентів (трасування)"):
        st.dataframe(pd.DataFrame([e.__dict__ for e in result.events]), hide_index=True)
        st.caption("Маршрут: " + " → ".join(result.route))
    with st.expander(f"Контекст з бази знань: {len(result.kb_citations)} джерел"):
        for c in result.kb_citations:
            st.write(f"- {c}")
    if not result.exportable:
        return

    st.markdown(result.markdown)
    name, text = service.export_artifact(result)
    st.download_button("⬇ Завантажити звіт аудиту (.md)", data=text.encode("utf-8"), file_name=name,
                       mime="text/markdown", key=f"download_{result.run_id}",
                       on_click=service.mark_exported, args=(result.run_id,))

    st.markdown("#### Людина в циклі: запис у базу знань")
    saved = st.session_state.get(f"saved_{result.run_id}")
    if saved:
        st.success(f"Збережено в базу знань: `{saved}`")
    else:
        st.text_input("Назва нотатки", key=f"note_title_{result.run_id}",
                      value=f"Аудит доступності — {report.get('screen_title', 'екран')}")
        approved = st.checkbox("Я перевірив(ла) звіт і погоджую його запис у базу знань",
                               key=f"approve_{result.run_id}")
        if st.button("💾 Зберегти в базу знань (Inbox/)", key=f"save_{result.run_id}"):
            try:
                path = service.save_to_kb(result, approved=approved,
                                          title=st.session_state.get(f"note_title_{result.run_id}"))
            except HumanApprovalRequired as exc:
                st.warning(f"Не збережено: {exc}")
            else:
                st.session_state[f"saved_{result.run_id}"] = path.name
                st.rerun()

    st.markdown("#### Оцінка результату")
    r1, r2, r3 = st.columns([1, 1, 4])
    comment = r3.text_input("Коментар (необов'язково)", key=f"comment_{result.run_id}",
                            label_visibility="collapsed", placeholder="Коментар до оцінки")
    if r1.button("👍 Корисно", key=f"up_{result.run_id}"):
        service.rate_run(result.run_id, 1, comment)
        st.toast("Оцінку збережено")
    if r2.button("👎 Не корисно", key=f"down_{result.run_id}"):
        service.rate_run(result.run_id, -1, comment)
        st.toast("Оцінку збережено")


# ---------------------------------------------------------------- вкладка 3
def _tab_history(service: WorkbenchService) -> None:
    st.subheader("Журнал запусків і метрики")
    m = service.metrics()
    c = st.columns(5)
    c[0].metric("Аудитів", m.audits)
    c[1].metric("Питань до БЗ", m.questions)
    c[2].metric("Сер. викликів LLM", m.avg_llm_calls)
    c[3].metric("Сер. час аудиту, с", m.avg_elapsed_s)
    c[4].metric("Позитивних оцінок", f"{m.positive_share}%" if m.rated else "—", help=f"оцінено запусків: {m.rated}")
    c = st.columns(3)
    c[0].metric("Збережено в БЗ", m.saved_to_kb)
    c[1].metric("Експортовано звітів", m.exported)
    c[2].metric("Помилок", m.errors)
    runs = service.runs()
    if not runs:
        st.info("Журнал порожній: запустіть аудит або поставте питання.")
        return
    df = pd.DataFrame(runs)
    st.dataframe(df[["id", "ts", "kind", "mode", "screen", "status", "llm_calls", "tokens", "elapsed_s",
                     "violations", "conformance", "kb_sources", "reviewed", "rating", "saved_path"]],
                 hide_index=True)
    st.download_button("⬇ Експорт журналу (CSV)", data=service.export_csv().encode("utf-8-sig"),
                       file_name="workbench_runs.csv", mime="text/csv", key="export_csv")
    with st.form("rate_form"):
        st.markdown("**Оцінити запуск з журналу**")
        ids = [r["id"] for r in runs if r["kind"] == "audit"]
        run_id = st.selectbox("Запуск", ids, key="rate_run_id") if ids else None
        rating = st.radio("Оцінка", ["👍 Корисно", "👎 Не корисно"], horizontal=True, key="rate_value")
        comment = st.text_input("Коментар", key="rate_comment")
        if st.form_submit_button("Зберегти оцінку") and run_id is not None:
            service.rate_run(int(run_id), 1 if rating.startswith("👍") else -1, comment)
            st.success(f"Оцінку запуску #{run_id} збережено")
