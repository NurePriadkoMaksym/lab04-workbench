"""Ліміти на сесію користувача (захист квоти безкоштовного ключа Gemini).

Лічильники живуть у st.session_state (будь-який MutableMapping), тож ліміт
діє на одну вкладку браузера і скидається з новою сесією.
"""

from __future__ import annotations

from collections.abc import MutableMapping
from typing import Any


class SessionLimits:
    AUDITS = "limit_audits_used"
    QUESTIONS = "limit_questions_used"

    def __init__(self, state: MutableMapping[str, Any], max_audits: int, max_questions: int):
        self.state = state
        self.max_audits = max_audits
        self.max_questions = max_questions
        state.setdefault(self.AUDITS, 0)
        state.setdefault(self.QUESTIONS, 0)

    @property
    def audits_left(self) -> int:
        return max(0, self.max_audits - int(self.state[self.AUDITS]))

    @property
    def questions_left(self) -> int:
        return max(0, self.max_questions - int(self.state[self.QUESTIONS]))

    def use_audit(self) -> bool:
        if self.audits_left <= 0:
            return False
        self.state[self.AUDITS] = int(self.state[self.AUDITS]) + 1
        return True

    def use_question(self) -> bool:
        if self.questions_left <= 0:
            return False
        self.state[self.QUESTIONS] = int(self.state[self.QUESTIONS]) + 1
        return True
