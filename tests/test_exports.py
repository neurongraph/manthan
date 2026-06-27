import json
from pathlib import Path
import pytest
import pandas as pd

from manthan.model import load_capability_model
from manthan.sidecar import load_sidecar
from manthan.storage import AssessmentSession, UserContext, Answer
from manthan.exports import export_json, export_answers_csv, export_scores_csv, export_excel
import openpyxl

MODEL_FIXTURE = Path(__file__).parent / "fixtures" / "minimal_model.yaml"
SIDECAR_FIXTURE = Path(__file__).parent / "fixtures" / "minimal_sidecar.yaml"


def make_session(model, tmp_path) -> AssessmentSession:
    from datetime import datetime, timezone
    session = AssessmentSession(
        model_id=model.model_id,
        model_version=model.version,
        sidecar_path=str(SIDECAR_FIXTURE),
        user_context=UserContext(
            assessment_id="test001",
            timestamp=datetime.now(timezone.utc),
            alias="tester",
            role="Senior Engineer",
        ),
        answers={
            "test_cap_1_q1": Answer(
                question_id="test_cap_1_q1",
                capability_id="test_cap_1",
                domain_id="test_domain",
                value=["unit_tests", "integration_tests"],
                score=100.0,
            ),
            "test_cap_1_q2": Answer(
                question_id="test_cap_1_q2",
                capability_id="test_cap_1",
                domain_id="test_domain",
                value="request_coverage",
                score=90.0,
            ),
        },
        capability_scores={"test_cap_1": 95.0, "test_cap_2": 60.0},
        domain_scores={"test_domain": 77.5},
        overall_level="L1",
        level_description="L1: Level One",
        confidence="high",
    )
    return session


def test_export_json(tmp_path):
    model = load_capability_model(MODEL_FIXTURE)
    session = make_session(model, tmp_path)
    path = export_json(session, tmp_path)
    assert path.exists()
    data = json.loads(path.read_text())
    assert data["model_id"] == "test_model"
    assert data["overall_level"] == "L1"
    assert "answers" in data


def test_export_answers_csv(tmp_path):
    model = load_capability_model(MODEL_FIXTURE)
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    session = make_session(model, tmp_path)
    path = export_answers_csv(session, model, sidecar, tmp_path)
    assert path.exists()
    df = pd.read_csv(path)
    assert "question_id" in df.columns
    assert "answer_value" in df.columns
    assert "score" in df.columns
    assert len(df) == 4  # minimal sidecar has 4 questions (2 per capability × 2 capabilities)


def test_export_scores_csv(tmp_path):
    model = load_capability_model(MODEL_FIXTURE)
    session = make_session(model, tmp_path)
    path = export_scores_csv(session, model, tmp_path)
    assert path.exists()
    df = pd.read_csv(path)
    assert "capability_id" in df.columns
    assert "capability_score" in df.columns
    assert "domain_score" in df.columns
    assert "overall_level" in df.columns


def test_export_excel(tmp_path):
    model = load_capability_model(MODEL_FIXTURE)
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    session = make_session(model, tmp_path)
    path = export_excel(session, model, sidecar, tmp_path)
    assert path.exists()
    wb = openpyxl.load_workbook(path)
    sheet_names = wb.sheetnames
    assert "Summary" in sheet_names
    assert "Domain Scores" in sheet_names
    assert "Capability Scores" in sheet_names
    assert "Answers" in sheet_names
    assert "Roadmap" in sheet_names
