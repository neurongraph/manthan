from __future__ import annotations
import json
from pathlib import Path

import pandas as pd

from manthan.model import CapabilityModel
from manthan.sidecar import CapabilityModelSidecar
from manthan.storage import AssessmentSession


def export_json(session: AssessmentSession, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "assessment.json"
    with path.open("w", encoding="utf-8") as f:
        json.dump(session.model_dump(mode="json"), f, indent=2, default=str)
    return path


def export_answers_csv(
    session: AssessmentSession,
    model: CapabilityModel,
    sidecar: CapabilityModelSidecar,
    output_dir: Path,
) -> Path:
    rows = []
    alias = session.user_context.alias if session.user_context else ""
    role = session.user_context.role if session.user_context else ""
    ts = str(session.started_at)

    for domain in model.domains:
        for cap_id in domain.capabilities:
            cap = model.get_capability(cap_id)
            cap_name = cap.name if cap else cap_id
            for question in sidecar.questions.get(cap_id, []):
                answer = session.answers.get(question.id)
                rows.append({
                    "assessment_id": session.assessment_id,
                    "model_id": session.model_id,
                    "model_version": session.model_version,
                    "timestamp": ts,
                    "user_alias": alias,
                    "role": role,
                    "domain_id": domain.id,
                    "domain_name": domain.name,
                    "capability_id": cap_id,
                    "capability_name": cap_name,
                    "question_id": question.id,
                    "question_text": question.prompt,
                    "answer_value": str(answer.value) if answer and not answer.skipped else "",
                    "score": answer.score if answer and not answer.skipped else 0.0,
                })

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "answers.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def export_scores_csv(
    session: AssessmentSession,
    model: CapabilityModel,
    output_dir: Path,
) -> Path:
    rows = []
    alias = session.user_context.alias if session.user_context else ""
    role = session.user_context.role if session.user_context else ""
    ts = str(session.started_at)

    for domain in model.domains:
        domain_score = session.domain_scores.get(domain.id, 0.0)
        for cap_id in domain.capabilities:
            cap = model.get_capability(cap_id)
            cap_name = cap.name if cap else cap_id
            rows.append({
                "assessment_id": session.assessment_id,
                "model_id": session.model_id,
                "model_version": session.model_version,
                "timestamp": ts,
                "user_alias": alias,
                "role": role,
                "domain_id": domain.id,
                "domain_name": domain.name,
                "capability_id": cap_id,
                "capability_name": cap_name,
                "capability_score": session.capability_scores.get(cap_id, 0.0),
                "domain_score": domain_score,
                "overall_level": session.overall_level or "",
                "confidence": session.confidence or "",
            })

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "scores.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def export_excel(
    session: AssessmentSession,
    model: CapabilityModel,
    sidecar: CapabilityModelSidecar,
    output_dir: Path,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "scores.xlsx"
    alias = session.user_context.alias if session.user_context else ""

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # Summary sheet
        summary_data = {
            "Field": ["Assessment ID", "Model", "Version", "User", "Overall Level", "Confidence", "Completed At"],
            "Value": [
                session.assessment_id,
                session.model_id,
                session.model_version,
                alias,
                session.overall_level or "",
                session.confidence or "",
                str(session.completed_at or ""),
            ],
        }
        pd.DataFrame(summary_data).to_excel(writer, sheet_name="Summary", index=False)

        # Domain scores sheet
        domain_rows = [
            {"domain_id": d.id, "domain_name": d.name, "score": session.domain_scores.get(d.id, 0.0)}
            for d in model.domains
        ]
        pd.DataFrame(domain_rows).to_excel(writer, sheet_name="Domain Scores", index=False)

        # Capability scores sheet
        cap_rows = []
        for d in model.domains:
            for cap_id in d.capabilities:
                cap = model.get_capability(cap_id)
                cap_rows.append({
                    "domain_name": d.name,
                    "capability_id": cap_id,
                    "capability_name": cap.name if cap else cap_id,
                    "score": session.capability_scores.get(cap_id, 0.0),
                })
        pd.DataFrame(cap_rows).to_excel(writer, sheet_name="Capability Scores", index=False)

        # Answers sheet
        answer_rows = []
        for cap_id in model.all_capability_ids():
            for q in sidecar.questions.get(cap_id, []):
                answer = session.answers.get(q.id)
                answer_rows.append({
                    "question_id": q.id,
                    "capability_id": cap_id,
                    "question": q.prompt,
                    "answer": str(answer.value) if answer and not answer.skipped else "skipped",
                    "score": answer.score if answer and not answer.skipped else 0.0,
                })
        pd.DataFrame(answer_rows).to_excel(writer, sheet_name="Answers", index=False)

        # Roadmap sheet
        roadmap_rows = [
            {
                "status": item.get("status", ""),
                "capability": item.get("capability_name", ""),
                "domain": item.get("domain_name", ""),
                "current_score": item.get("current_score", 0.0),
                "guidance": item.get("guidance", ""),
            }
            for item in session.roadmap
        ]
        pd.DataFrame(roadmap_rows).to_excel(writer, sheet_name="Roadmap", index=False)

    return path
