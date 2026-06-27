from __future__ import annotations
from pathlib import Path

from manthan.model import CapabilityModel
from manthan.sidecar import CapabilityModelSidecar
from manthan.storage import AssessmentSession


def generate_markdown_report(
    session: AssessmentSession,
    model: CapabilityModel,
    sidecar: CapabilityModelSidecar,
    output_dir: Path,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    alias = session.user_context.alias if session.user_context else "unknown"

    lines += [
        f"# Manthan Assessment Report",
        f"",
        f"**Assessed:** {alias}",
        f"**Date:** {session.started_at.strftime('%Y-%m-%d')}",
        f"**Model:** {model.name} v{model.version}",
        f"",
        f"---",
        f"",
        f"## Overall Maturity",
        f"",
        f"**{session.level_description or session.overall_level}**",
        f"",
        f"Confidence: {session.confidence}",
        f"",
        f"---",
        f"",
        f"## Domain Scores",
        f"",
        f"| Domain | Score |",
        f"| ------ | ----- |",
    ]
    for domain in model.domains:
        score = session.domain_scores.get(domain.id, 0.0)
        lines.append(f"| {domain.name} | {score:.0f}/100 |")

    lines += [
        f"",
        f"---",
        f"",
        f"## Capability Scores",
        f"",
        f"| Capability | Domain | Score |",
        f"| ---------- | ------ | ----- |",
    ]
    for domain in model.domains:
        for cap_id in domain.capabilities:
            cap = model.get_capability(cap_id)
            score = session.capability_scores.get(cap_id, 0.0)
            cap_name = cap.name if cap else cap_id
            lines.append(f"| {cap_name} | {domain.name} | {score:.0f}/100 |")

    lines += [
        f"",
        f"---",
        f"",
        f"## Radar Chart",
        f"",
        f"See `radar_chart.png` in this folder.",
        f"",
        f"---",
        f"",
        f"## Learning Roadmap",
        f"",
    ]
    if session.roadmap:
        for item in session.roadmap:
            status = item.get("status", "")
            if status == "blocking":
                lines.append(f"### {item.get('capability_name', '')} _(blocking — required for next level)_")
            elif status == "needs_reinforcement":
                lines.append(f"### {item.get('capability_name', '')} _(needs reinforcement)_")
            else:
                continue
            lines.append(f"")
            lines.append(f"{item.get('guidance', '')}")
            lines.append(f"")
    else:
        lines.append("*No roadmap items.*")

    lines += [
        f"",
        f"---",
        f"",
        f"## Scoring Notes",
        f"",
        f"- Scores are deterministic and evidence-based.",
        f"- Each capability is scored from two questions (0–100 each), averaged.",
        f"- Numeric scores are shown for transparency in this report.",
        f"- Overall level is determined by the configured expectation thresholds.",
    ]

    path = output_dir / "report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
