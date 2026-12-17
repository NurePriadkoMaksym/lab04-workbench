"""Рисунки для звіту: схема шарів, граф агентів з вузлом kb_context, вивід pytest.

Запуск: uv run --with matplotlib --with pillow python docs/make_figures.py
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "docs" / "img"
IMG.mkdir(exist_ok=True)
EDGE = "#374151"
plt.rcParams["font.family"] = "DejaVu Sans"


def box(ax, x, y, w, h, text, fc, fs=8.5, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                                fc=fc, ec=EDGE, lw=1.0))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")


def arrow(ax, a, b, color=EDGE, rad=0.0, label=""):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=11, color=color, lw=0.9,
                                 connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, label, fontsize=7.5, color="#1d4ed8", ha="center",
                va="center", bbox=dict(fc="white", ec="none", pad=0.4))


def layers() -> None:
    fig, ax = plt.subplots(figsize=(11, 9.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")
    bands = [
        (9.0, "#eef2ff", "UI Layer — інтерфейс (Streamlit)"),
        (7.2, "#ecfdf5", "Service Layer — прикладна логіка"),
        (4.75, "#fffbeb", "Adapter Layer — адаптери та інтеграція"),
        (1.6, "#f5f3ff", "External Systems Layer — зовнішні системи"),
    ]
    heights = {9.0: 1.5, 7.2: 1.3, 4.75: 3.0, 1.6: 2.3}
    for y, color, title in bands:
        h = heights[y]
        ax.add_patch(FancyBboxPatch((0.15, y - h / 2), 11.7, h, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc=color, ec="#cbd5e1", lw=0.8))
        ty = y - h / 2 + 0.2 if y < 2 else y + h / 2 - 0.22
        ax.text(0.3, ty, title, fontsize=9, weight="bold", color="#334155", va="center")

    ui = {"kb": (2.6, 8.8), "team": (6.0, 8.8), "hist": (9.4, 8.8)}
    box(ax, *ui["kb"], 2.9, 0.6, "База знань\nчат, джерела obsidian://", "#dbeafe")
    box(ax, *ui["team"], 2.9, 0.6, "Команда агентів\nst.status, експорт, HITL", "#dbeafe")
    box(ax, *ui["hist"], 2.9, 0.6, "Історія і метрики\nоцінки, CSV", "#dbeafe")
    ax.text(6.0, 8.27, "workbench/ui.py · streamlit_app.py / tests/demo_app.py · @st.cache_resource, st.session_state",
            fontsize=7.5, ha="center", color="#475569")

    svc = (6.0, 7.05)
    box(ax, *svc, 9.6, 0.75, "workbench/service.py — WorkbenchService\n"
        "ask_kb · prepare_upload · run_audit · export_artifact · save_to_kb · rate_run · runs · metrics · export_csv",
        "#bbf7d0", fs=8.5)
    for p in ui.values():
        arrow(ax, (p[0], p[1] - 0.3), (p[0], svc[1] + 0.38))

    ad = {
        "assistant": (1.45, 5.3, "kb_assistant.py\nUC1: RAG-відповідь\nз посиланнями"),
        "runner": (3.85, 5.3, "agent_runner.py\nUC2: граф ADK,\nподії, трасування"),
        "upload": (6.25, 5.3, "screen_input.py\nHTML/TSX, опис\nзнімка екрана"),
        "export": (8.6, 5.3, "exporter.py\nUC3 .md артефакт\nUC4 → Inbox/"),
        "journal": (10.8, 5.3, "journal.py\nUC5: SQLite,\nметрики, CSV"),
    }
    for x, y, t in ad.values():
        box(ax, x, y, 2.05, 0.9, t, "#fde68a", fs=7.8)
        arrow(ax, (svc[0] + (x - svc[0]) * 0.75, svc[1] - 0.38), (x, y + 0.45))
    box(ax, 3.85, 3.95, 2.3, 0.7, "app/ (ЛР 3): workflow.py\n+ kb_context.py → kb/", "#fed7aa", fs=7.8)
    box(ax, 1.45, 3.95, 2.05, 0.7, "kb/ (ЛР 2)\nKnowledgeBase, store", "#fed7aa", fs=7.8)
    box(ax, 7.4, 3.95, 2.6, 0.7, "limits.py · config.py · llm.py\nліміти, .env, Gemini/підміна", "#fef3c7", fs=7.8)
    arrow(ax, (3.85, 4.85), (3.85, 4.3))
    arrow(ax, (1.45, 4.85), (1.45, 4.3))
    arrow(ax, (2.7, 3.95), (2.48, 3.95))

    ext = {
        "gemini": (2.0, 1.5, "Gemini API (AI Studio)\nLLM агентів, асистент,\nопис знімка, ембединги", "#e9d5ff"),
        "chroma": (5.0, 1.5, "Chroma (ЛР 2)\nіндекс tasky_kb\n85 фрагментів", "#e9d5ff"),
        "vault": (8.0, 1.5, "Obsidian vault\nkb-vault + Inbox/\n(погоджені звіти)", "#e9d5ff"),
        "sqlite": (10.6, 1.5, "SQLite\nworkbench.db", "#e9d5ff"),
    }
    for x, y, t, c in ext.values():
        box(ax, x, y, 2.5, 0.95, t, c, fs=7.8)
    arrow(ax, (3.85, 3.6), (2.3, 1.98))
    arrow(ax, (1.45, 3.6), (4.6, 1.98), rad=0.15)
    arrow(ax, (1.0, 4.85), (1.2, 1.98), rad=0.1)
    arrow(ax, (6.25, 4.85), (2.8, 1.98), rad=-0.1)
    arrow(ax, (1.9, 3.6), (7.6, 1.98), rad=0.25)
    arrow(ax, (8.6, 4.85), (8.0, 1.98))
    arrow(ax, (10.8, 4.85), (10.6, 1.98))
    fig.savefig(IMG / "architecture.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("saved architecture.png")


def graph() -> None:
    fig, ax = plt.subplots(figsize=(9, 12))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 14)
    ax.axis("off")
    LLM, FUNC, JOIN, KB = "#dbeafe", "#e5e7eb", "#fde68a", "#bbf7d0"
    n = {
        "START": (5, 13.4, "#f3f4f6", "START"),
        "validate": (5, 12.2, FUNC, "validate_request\n(функція)"),
        "kb": (5, 10.9, KB, "kb_context (ЛР 4)\nпошук у базі знань"),
        "perc": (2, 9.5, LLM, "perceivable_auditor\n(LLM)"),
        "oper": (5, 9.5, LLM, "operable_auditor\n(LLM)"),
        "und": (8, 9.5, LLM, "understandable_auditor\n(LLM)"),
        "join": (5, 8.1, JOIN, "audit_join\n(JoinNode)"),
        "writer": (5, 6.6, LLM, "report_writer (LLM)\n+ {kb_context?}"),
        "check": (5, 5.1, FUNC, "check_report\n(формат WCAG, kb_refs)"),
        "critic": (5, 3.6, LLM, "report_critic\n(LLM)"),
        "decide": (5, 2.1, FUNC, "decide\n(лічильник)"),
        "build": (8.3, 0.7, FUNC, "build_report\n(функція)"),
    }
    w, h = 2.8, 0.85
    for x, y, c, t in n.values():
        box(ax, x, y, w, h, t, c, fs=9)

    def a(p, q, label="", rad=0.0, s=None, e=None):
        arrow(ax, s or (n[p][0], n[p][1] - h / 2), e or (n[q][0], n[q][1] + h / 2), rad=rad, label=label)

    a("START", "validate")
    a("validate", "kb", "valid")
    for k in ("perc", "oper", "und"):
        a("kb", k)
        a(k, "join")
    a("join", "writer")
    a("writer", "check")
    a("check", "critic", "valid")
    a("critic", "decide")
    a("check", "writer", "invalid", rad=-0.9, s=(5 - w / 2, 5.1), e=(5 - w / 2, 6.6))
    a("decide", "writer", "revise", rad=-0.55, s=(5 - w / 2, 2.1), e=(5 - w / 2 + 0.2, 6.6 - h / 2))
    a("decide", "build", "approve / stop", s=(5 + w / 2, 2.1), e=(7.6, 0.7 + h / 2))
    a("check", "build", "give_up", rad=-0.25, s=(5 + w / 2, 5.1), e=(8.3, 0.7 + h / 2))
    ax.plot([5 + w / 2, 9.85, 9.85], [12.2, 12.2, 1.6], color=EDGE, lw=0.9)
    ax.add_patch(FancyArrowPatch((9.85, 1.6), (9.85, 0.7 + h / 2), arrowstyle="-|>", mutation_scale=11,
                                 color=EDGE, lw=0.9))
    ax.text(9.85, 7.6, "invalid", fontsize=7.5, color="#1d4ed8", ha="center", va="center", rotation=90,
            bbox=dict(fc="white", ec="none", pad=0.4))
    ax.annotate("контекст → стан kb_context,\nkb_citations", xy=(6.4, 10.9), xytext=(7.2, 11.6), fontsize=8,
                color="#166534", arrowprops=dict(arrowstyle="-", color="#166534", lw=0.6))
    ax.annotate("читає {kb_context?}", xy=(6.4, 6.6), xytext=(7.3, 7.2), fontsize=8, color="#166534",
                arrowprops=dict(arrowstyle="-", color="#166534", lw=0.6))
    fig.savefig(IMG / "graph.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("saved graph.png")


def pytest_image() -> None:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    out = subprocess.run(["uv", "run", "pytest", "-v", "-p", "no:warnings", "--no-header", "-p", "no:cacheprovider"],
                         capture_output=True, text=True, encoding="utf-8", env=env, cwd=ROOT).stdout
    lines = ["$ uv run pytest -v"] + [ln for ln in out.splitlines() if ln.strip()]
    (IMG / "pytest.txt").write_text(out, encoding="utf-8")
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 15)
    lh = 20
    width = max(font.getlength(ln) for ln in lines) + 40
    img = Image.new("RGB", (int(width), lh * len(lines) + 30), "#0c0c0c")
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        color = "#e5e5e5"
        if "PASSED" in ln or " passed" in ln:
            color = "#4ade80"
        if "FAILED" in ln or "failed" in ln:
            color = "#f87171"
        d.text((20, 15 + i * lh), ln, font=font, fill=color)
    img.save(IMG / "pytest.png")
    print("saved pytest.png |", lines[-1])


if __name__ == "__main__":
    layers()
    graph()
    if "--no-pytest" not in sys.argv:
        pytest_image()
