from __future__ import annotations
from typing import Any
from pydantic import BaseModel


class Answer(BaseModel):
    question_id: str
    capability_id: str
    domain_id: str
    value: str | list[str] | None = None
    score: float = 0.0
    skipped: bool = False
