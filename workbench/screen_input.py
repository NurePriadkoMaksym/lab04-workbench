"""Додаткова функція варіанта 10: завантаження HTML/коду екрана або знімка екрана.

Текстові файли (HTML, JSX/TSX, Vue, TXT, MD) очищуються від <script>, <style>
і коментарів і обрізаються до MAX_SCREEN_CHARS. Знімок екрана (PNG, JPEG,
WEBP) сервіс перетворює на текстовий опис мультимодальною моделлю; опис
показується дизайнеру для перевірки ПЕРЕД запуском аудиту.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .config import MAX_SCREEN_CHARS, MAX_UPLOAD_MB

TEXT_EXT = {".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte", ".txt", ".md"}
IMAGE_MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
UPLOAD_TYPES = sorted(e.lstrip(".") for e in TEXT_EXT | set(IMAGE_MIME))

_SCRIPT = re.compile(r"<script\b[^>]*>.*?</script\s*>", re.I | re.S)
_STYLE = re.compile(r"<style\b[^>]*>.*?</style\s*>", re.I | re.S)
_COMMENT = re.compile(r"<!--.*?-->", re.S)
_BLANK_LINES = re.compile(r"\n\s*\n\s*\n+")

DESCRIBE_SYSTEM = """ROLE: screen_describer — описувач екрана для аудиту доступності.
Опиши знімок екрана українською як структурований текст для аудитора WCAG 2.2:
заголовки, навігація, поля форм (чи видно підписи), кнопки й іконки (чи є текст),
зображення, кольори тексту і фону (приблизні HEX), розмір дрібних елементів,
повідомлення про помилки, порядок елементів. Лише те, що видно; не вигадуй код.
До 2500 символів."""


class UploadError(ValueError):
    """Файл не підтримується або завеликий."""


@dataclass
class ScreenInput:
    kind: str  # "text" | "image"
    name: str
    text: str = ""
    image: bytes = b""
    mime_type: str = ""
    truncated: bool = False


def clean_markup(text: str, limit: int = MAX_SCREEN_CHARS) -> tuple[str, bool]:
    text = _SCRIPT.sub("", text)
    text = _STYLE.sub("", text)
    text = _COMMENT.sub("", text)
    text = _BLANK_LINES.sub("\n\n", text).strip()
    if len(text) > limit:
        return text[:limit], True
    return text, False


def read_upload(name: str, data: bytes) -> ScreenInput:
    ext = Path(name).suffix.lower()
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise UploadError(f"Файл більший за {MAX_UPLOAD_MB} МБ")
    if ext in IMAGE_MIME:
        return ScreenInput(kind="image", name=name, image=data, mime_type=IMAGE_MIME[ext])
    if ext in TEXT_EXT:
        try:
            raw = data.decode("utf-8")
        except UnicodeDecodeError:
            raw = data.decode("cp1251", errors="replace")
        text, truncated = clean_markup(raw)
        if not text:
            raise UploadError("Файл порожній")
        return ScreenInput(kind="text", name=name, text=text, truncated=truncated)
    raise UploadError(f"Непідтримуваний тип файлу {ext or '(без розширення)'}; дозволено: {', '.join(UPLOAD_TYPES)}")
