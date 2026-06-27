from __future__ import annotations
from datetime import datetime
from pathlib import Path

import yaml
from pydantic import BaseModel, model_validator


class QuestionOption(BaseModel):
    id: str
    text: str
    score: int


class Question(BaseModel):
    id: str
    capability_id: str
    type: str  # evidence_checklist | multi_select | single_choice | scenario_choice | frequency_scale | free_text
    prompt: str
    help_text: str = ""
    options: list[QuestionOption] = []
    required: bool = True

    @model_validator(mode="after")
    def validate_type(self) -> Question:
        valid = {"evidence_checklist", "multi_select", "single_choice", "scenario_choice", "frequency_scale", "free_text"}
        if self.type not in valid:
            raise ValueError(f"Unknown question type: {self.type!r}. Must be one of {valid}")
        return self


class CoachingNote(BaseModel):
    low: str
    emerging: str
    competent: str
    strong: str


class CapabilityHelper(BaseModel):
    capability_id: str
    helper_text: str
    coaching: CoachingNote
    roadmap_guidance: str
    research_notes: list[str] = []
    citations: list[str] = []


class DomainPrimer(BaseModel):
    domain_id: str
    what_it_means: str
    why_it_matters: str
    examples: list[str]
    deeper_explanation: str = ""


class CapabilityModelSidecar(BaseModel):
    model_id: str
    model_version: str
    generated_at: datetime
    generator_model: str
    domain_primers: dict[str, DomainPrimer]
    capability_helpers: dict[str, CapabilityHelper]
    questions: dict[str, list[Question]]  # capability_id -> [q1, q2]

    def covers_capability(self, capability_id: str) -> bool:
        return (
            capability_id in self.capability_helpers
            and capability_id in self.questions
            and len(self.questions[capability_id]) > 0
        )

    def missing_capabilities(self, capability_ids: list[str]) -> list[str]:
        return [cid for cid in capability_ids if not self.covers_capability(cid)]


def load_sidecar(path: Path) -> CapabilityModelSidecar:
    if not path.exists():
        raise FileNotFoundError(f"Sidecar not found: {path}")
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return CapabilityModelSidecar(**data)


def validate_sidecar_compatibility(
    sidecar: CapabilityModelSidecar,
    model_id: str,
    model_version: str,
    all_capability_ids: list[str],
) -> list[str]:
    """Returns a list of error strings. Empty list means compatible."""
    errors: list[str] = []
    if sidecar.model_id != model_id:
        errors.append(f"Sidecar model_id '{sidecar.model_id}' does not match model '{model_id}'")
    if sidecar.model_version != model_version:
        errors.append(
            f"Sidecar model_version '{sidecar.model_version}' does not match model version '{model_version}'"
        )
    missing = sidecar.missing_capabilities(all_capability_ids)
    for cap_id in missing:
        errors.append(f"Sidecar is missing questions or helper for capability: {cap_id}")
    return errors
