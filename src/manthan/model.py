from __future__ import annotations
from pathlib import Path

import yaml
from pydantic import BaseModel, model_validator


class LevelDefinition(BaseModel):
    name: str
    description: str = ""
    order: int


class ExpectationLabel(BaseModel):
    threshold: int
    description: str = ""


class Domain(BaseModel):
    id: str
    name: str
    description: str
    primary_concern: str
    capabilities: list[str]


class Capability(BaseModel):
    id: str
    name: str
    domain_id: str
    description: str
    examples: list[str] = []
    hints: list[str] = []
    level_expectations: dict[str, str] = {}


class CapabilityModel(BaseModel):
    model_id: str
    name: str
    version: str
    levels: dict[str, LevelDefinition]
    level_order: list[str]
    expectation_labels: dict[str, ExpectationLabel]
    domains: list[Domain]
    capabilities: list[Capability]

    @model_validator(mode="after")
    def validate_level_order_refs(self) -> CapabilityModel:
        for level_id in self.level_order:
            if level_id not in self.levels:
                raise ValueError(f"level_order references undefined level: {level_id}")
        return self

    @model_validator(mode="after")
    def validate_domain_capability_refs(self) -> CapabilityModel:
        cap_ids = {c.id for c in self.capabilities}
        for domain in self.domains:
            for cap_id in domain.capabilities:
                if cap_id not in cap_ids:
                    raise ValueError(
                        f"Domain '{domain.id}' references undefined capability: {cap_id}"
                    )
        return self

    def get_capability(self, capability_id: str) -> Capability | None:
        return next((c for c in self.capabilities if c.id == capability_id), None)

    def get_domain(self, domain_id: str) -> Domain | None:
        return next((d for d in self.domains if d.id == domain_id), None)

    def capabilities_for_domain(self, domain_id: str) -> list[Capability]:
        domain = self.get_domain(domain_id)
        if domain is None:
            return []
        ordered = [
            c for c in self.capabilities if c.id in domain.capabilities
        ]
        ordered.sort(key=lambda c: domain.capabilities.index(c.id))
        return ordered

    def all_capability_ids(self) -> list[str]:
        return [c.id for c in self.capabilities]


def load_capability_model(path: Path) -> CapabilityModel:
    if not path.exists():
        raise FileNotFoundError(f"Capability model not found: {path}")
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return CapabilityModel(**data)
