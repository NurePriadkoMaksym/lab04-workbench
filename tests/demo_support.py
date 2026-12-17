"""Підмінні компоненти для тестів і демонстраційного режиму (жодних звернень до API).

* ScriptedLlm (tests/fake_llm.py) — відповідає за кожного агента графа за роллю;
* FakeTextLlm — асистент бази знань і описувач знімка екрана;
* демо-база знань: дві нотатки tests/demo_vault, офлайн-ембедер HashEmbedder
  з ЛР 2 і колекція Chroma в пам'яті.
"""

from __future__ import annotations

import copy
import re
import shutil
import uuid
from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings

from kb.embedder import HashEmbedder
from kb.indexer import index_vault
from kb.store import open_collection
from kb.tools import KnowledgeBase
from tests import fixtures
from tests.fake_llm import ScriptedLlm
from workbench.journal import Journal
from workbench.llm import LlmReply
from workbench.service import WorkbenchService

DEMO_VAULT = Path(__file__).resolve().parent / "demo_vault"
DEMO_MAX_DISTANCE = 0.98  # мішок слів дає великі відстані, тому поріг демо-режиму м'якший

_SOURCE_RE = re.compile(r'source="(\[\[[^"]+\]\])"')


class FakeTextLlm:
    """Відповідає першим знайденим фрагментом і посиланням на нього."""

    model_name = "fake-text"

    def __init__(self, cite_unknown: bool = False):
        self.cite_unknown = cite_unknown
        self.prompts: list[str] = []
        self.images = 0

    def generate(self, system: str, prompt: str) -> LlmReply:
        self.prompts.append(prompt)
        sources = _SOURCE_RE.findall(prompt)
        first = sources[0] if sources else ""
        text = f"Демо-відповідь на основі бази знань {first}."
        if self.cite_unknown:
            text += " Також див. [[Неіснуюча нотатка]]."
        return LlmReply(text=text, tokens=42)

    def describe_image(self, system: str, image: bytes, mime_type: str) -> LlmReply:
        self.images += 1
        return LlmReply(text="Екран входу: поле Email без підпису, кнопка-іконка без тексту, сірий текст на білому.",
                        tokens=10)


def demo_script() -> dict:
    return copy.deepcopy(fixtures.script())


def build_kb(vault: Path) -> KnowledgeBase:
    client = chromadb.EphemeralClient(settings=ChromaSettings(anonymized_telemetry=False))
    embedder = HashEmbedder()
    collection = open_collection(client, embedder, name=f"demo_{uuid.uuid4().hex[:8]}")
    index_vault(vault, collection, embedder)
    return KnowledgeBase(collection, embedder, vault=vault, top_k=4, max_distance=DEMO_MAX_DISTANCE)


def build_demo_service(data_dir: Path, script: dict | None = None, text_llm=None) -> WorkbenchService:
    """Сервіс демо-режиму: копія демо-сховища в data_dir, журнал data_dir/workbench.db."""
    data_dir = Path(data_dir)
    vault = data_dir / "demo_vault"
    if not vault.exists():
        shutil.copytree(DEMO_VAULT, vault)
    return WorkbenchService(
        model=ScriptedLlm(script=script or demo_script()),
        kb=build_kb(vault),
        text_llm=text_llm or FakeTextLlm(),
        journal=Journal(data_dir / "workbench.db"),
        vault=vault,
        model_name="demo-scripted",
        mode="demo",
    )
