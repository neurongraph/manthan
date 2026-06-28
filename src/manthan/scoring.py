from __future__ import annotations
from dataclasses import dataclass

from manthan.model import CapabilityModel, Domain
from manthan.sidecar import Question
from manthan.storage import Answer


def compute_capability_score(
    capability_id: str,
    answers: dict[str, Answer],
    questions: list[Question],
) -> float:
    """Returns 0-100. Unanswered and skipped questions score 0."""
    if not questions:
        return 0.0

    scores: list[float] = []
    for question in questions:
        answer = answers.get(question.id)
        if answer is None or answer.skipped:
            scores.append(0.0)
            continue

        if question.type in ("single_choice", "scenario_choice", "frequency_scale"):
            option = next((o for o in question.options if o.id == answer.value), None)
            scores.append(float(option.score) if option else 0.0)

        elif question.type in ("multi_select", "evidence_checklist"):
            selected = set(answer.value or [])
            total = sum(o.score for o in question.options if o.id in selected)
            scores.append(min(100.0, float(total)))

        else:
            scores.append(0.0)

    return sum(scores) / len(scores)


def compute_domain_score(
    domain: Domain,
    capability_scores: dict[str, float],
    capability_weights: dict[str, float] | None = None,
) -> float:
    """Weighted average of capability scores. Equal weights by default."""
    cap_ids = domain.capabilities
    if not cap_ids:
        return 0.0
    weights = capability_weights or {cid: 1.0 for cid in cap_ids}
    total_weight = sum(weights.get(cid, 1.0) for cid in cap_ids)
    if total_weight == 0:
        return 0.0
    weighted_sum = sum(
        capability_scores.get(cid, 0.0) * weights.get(cid, 1.0)
        for cid in cap_ids
    )
    return weighted_sum / total_weight


def compute_overall_level(
    model: CapabilityModel,
    capability_scores: dict[str, float],
) -> tuple[str, str]:
    """
    Returns (level_id, description).
    Finds the highest level where all core capability expectations are met.
    """
    core_threshold = model.expectation_labels.get("core")
    threshold = core_threshold.threshold if core_threshold else 70
    emerging_threshold = model.expectation_labels.get("emerging")
    emerging_min = emerging_threshold.threshold if emerging_threshold else 45
    strong_label = model.expectation_labels.get("strong")
    strong_min = strong_label.threshold if strong_label else 85

    qualified_level: str | None = None

    for level_id in model.level_order:
        core_caps = [
            cap for cap in model.capabilities
            if cap.level_expectations.get(level_id) == "core"
        ]
        if not core_caps:
            continue
        all_core_met = all(
            capability_scores.get(cap.id, 0.0) >= threshold
            for cap in core_caps
        )
        if all_core_met:
            qualified_level = level_id
        else:
            break

    if qualified_level is None:
        first_level_id = model.level_order[0]
        first_level_name = model.levels[first_level_id].name
        return f"below_{first_level_id}", f"Below {first_level_id}: developing foundational {first_level_name.lower()} skills"

    level_name = model.levels[qualified_level].name
    description = f"{qualified_level}: {level_name}"

    # Annotate strong foundations (previous level caps all >= strong_min)
    level_idx = model.level_order.index(qualified_level)
    if level_idx > 0:
        prev_level = model.level_order[level_idx - 1]
        prev_core = [c for c in model.capabilities if c.level_expectations.get(prev_level) == "core"]
        if prev_core and all(capability_scores.get(c.id, 0.0) >= strong_min for c in prev_core):
            prev_name = model.levels[prev_level].name
            description += f" with strong {prev_name} foundation"

    # Annotate emerging next level
    if level_idx + 1 < len(model.level_order):
        next_level = model.level_order[level_idx + 1]
        next_core = [c for c in model.capabilities if c.level_expectations.get(next_level) == "core"]
        if next_core:
            emerging_count = sum(
                1 for c in next_core
                if capability_scores.get(c.id, 0.0) >= emerging_min
            )
            if emerging_count > 0:
                next_name = model.levels[next_level].name
                description += f" and emerging {next_name} capability"

    return qualified_level, description


def compute_confidence(
    questions: list[Question],
    answers: dict[str, Answer],
) -> str:
    """Returns 'high', 'medium', or 'low' based on answer completeness."""
    total = len(questions)
    if total == 0:
        return "low"
    incomplete = sum(
        1 for q in questions
        if q.id not in answers or answers[q.id].skipped
    )
    ratio = incomplete / total
    if ratio < 0.1:
        return "high"
    if ratio < 0.3:
        return "medium"
    return "low"


@dataclass
class RoadmapItem:
    capability_id: str
    capability_name: str
    domain_name: str
    current_score: float
    target_level: str
    status: str  # "blocking" | "needs_reinforcement" | "strong" | "stretch"
    guidance: str


def generate_roadmap(
    model: CapabilityModel,
    capability_scores: dict[str, float],
    qualified_level: str,
    sidecar_helpers: dict,
) -> list[RoadmapItem]:
    """
    Groups capabilities into:
    - blocking: core for next level, score < threshold
    - needs_reinforcement: core for current level, score < strong_min
    - strong: core for current level, score >= strong_min
    - stretch: core for levels beyond next
    """
    core_threshold = model.expectation_labels.get("core")
    threshold = core_threshold.threshold if core_threshold else 70
    strong_label = model.expectation_labels.get("strong")
    strong_min = strong_label.threshold if strong_label else 85

    level_idx = model.level_order.index(qualified_level) if qualified_level in model.level_order else -1
    next_level = model.level_order[level_idx + 1] if level_idx + 1 < len(model.level_order) else None

    items: list[RoadmapItem] = []

    for cap in model.capabilities:
        score = capability_scores.get(cap.id, 0.0)
        domain = model.get_domain(cap.domain_id)
        domain_name = domain.name if domain else cap.domain_id
        helper = sidecar_helpers.get(cap.id)
        guidance = helper.roadmap_guidance if helper else ""

        level_for_cap = next(
            (lvl for lvl in model.level_order if cap.level_expectations.get(lvl) == "core"),
            None,
        )

        if next_level and cap.level_expectations.get(next_level) == "core" and score < threshold:
            status = "blocking"
        elif level_for_cap == qualified_level and score < strong_min:
            status = "needs_reinforcement"
        elif level_for_cap == qualified_level and score >= strong_min:
            status = "strong"
        elif level_for_cap and model.level_order.index(level_for_cap) > (level_idx + 1 if level_idx >= 0 else 0):
            status = "stretch"
        else:
            continue

        items.append(RoadmapItem(
            capability_id=cap.id,
            capability_name=cap.name,
            domain_name=domain_name,
            current_score=score,
            target_level=next_level or qualified_level,
            status=status,
            guidance=guidance,
        ))

    priority = {"blocking": 0, "needs_reinforcement": 1, "strong": 2, "stretch": 3}
    items.sort(key=lambda i: (priority.get(i.status, 9), -i.current_score))
    return items
