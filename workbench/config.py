"""Налаштування робочого місця з оточення (.env) і перевірка конфігурації."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent.parent

# Ліміти (обґрунтування — у звіті, розділ «Безпека і людина в циклі»)
MAX_AUDITS_PER_SESSION = 5
MAX_QUESTIONS_PER_SESSION = 30
MAX_SCREEN_CHARS = 12_000  # = app.nodes.MAX_REQUEST_CHARS
MAX_UPLOAD_MB = 5          # = .streamlit/config.toml server.maxUploadSize


@dataclass
class Settings:
    gemini_api_key: str
    model: str
    vault: Path
    chroma_path: Path
    collection: str
    embed_model: str
    db_path: Path
    max_audits: int = MAX_AUDITS_PER_SESSION
    max_questions: int = MAX_QUESTIONS_PER_SESSION

    @classmethod
    def from_env(cls, env_file: Path | None = None) -> Settings:
        load_dotenv(env_file or PROJECT_DIR / ".env")
        vault = os.getenv("OBSIDIAN_VAULT") or os.getenv("KB_VAULT") or ""
        chroma = os.getenv("CHROMA_PATH") or ""
        return cls(
            gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
            model=os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite").strip(),
            vault=Path(vault) if vault else Path(),
            chroma_path=Path(chroma) if chroma else Path(),
            collection=os.getenv("KB_COLLECTION", "tasky_kb"),
            embed_model=os.getenv("EMBED_MODEL", "gemini-embedding-001"),
            db_path=Path(os.getenv("WORKBENCH_DB", str(PROJECT_DIR / "workbench.db"))),
        )

    def problems(self) -> list[str]:
        """Перелік проблем конфігурації (порожній — можна запускати). Значення ключа не розкриваються."""
        out: list[str] = []
        if not self.gemini_api_key or self.gemini_api_key == "your-api-key-here":
            out.append("Не задано GEMINI_API_KEY у файлі .env")
        if not str(self.vault) or str(self.vault) == "." or not self.vault.is_dir():
            out.append("OBSIDIAN_VAULT не задано або папки сховища Obsidian не існує")
        if not str(self.chroma_path) or str(self.chroma_path) == "." or not self.chroma_path.is_dir():
            out.append("CHROMA_PATH не задано або індексу Chroma не існує (запустіть python -m kb.indexer)")
        return out
