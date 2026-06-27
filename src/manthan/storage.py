from __future__ import annotations
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class Answer(BaseModel):
    question_id: str
    capability_id: str
    domain_id: str
    value: str | list[str] | None = None
    score: float = 0.0
    skipped: bool = False


class UserContext(BaseModel):
    assessment_id: str
    timestamp: datetime
    alias: str = ""
    role: str = ""
    years_experience: int = 0
    ai_usage_frequency: str = ""
    engineering_context: str = ""
    tailoring_context: str = ""


class AssessmentSession(BaseModel):
    assessment_id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    model_id: str
    model_version: str
    sidecar_path: str
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None
    user_context: UserContext | None = None
    answers: dict[str, Answer] = {}
    current_domain_idx: int = 0
    current_capability_idx: int = 0
    current_question_idx: int = 0
    status: str = "in_progress"
    capability_scores: dict[str, float] = {}
    domain_scores: dict[str, float] = {}
    overall_level: str | None = None
    level_description: str | None = None
    confidence: str | None = None
    roadmap: list[dict[str, Any]] = []


class SessionStore:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def _session_dir(self, session: AssessmentSession) -> Path:
        ts = session.started_at.strftime("%Y-%m-%d_%H%M")
        alias = session.user_context.alias if session.user_context else "unknown"
        folder = f"{ts}_{alias}"
        return self.output_dir / "assessments" / folder

    def save(self, session: AssessmentSession) -> Path:
        session_dir = self._session_dir(session)
        session_dir.mkdir(parents=True, exist_ok=True)
        path = session_dir / "assessment.json"
        with path.open("w", encoding="utf-8") as f:
            json.dump(session.model_dump(mode="json"), f, indent=2, default=str)
        return path

    def load(self, path: Path) -> AssessmentSession:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        return AssessmentSession(**data)

    def list_sessions(self) -> list[Path]:
        assessments_dir = self.output_dir / "assessments"
        if not assessments_dir.exists():
            return []
        return sorted(
            [p / "assessment.json" for p in assessments_dir.iterdir() if (p / "assessment.json").exists()],
            reverse=True,
        )

    def find_incomplete(self) -> list[Path]:
        sessions = []
        for path in self.list_sessions():
            try:
                session = self.load(path)
                if session.status == "in_progress":
                    sessions.append(path)
            except Exception:
                pass
        return sessions
