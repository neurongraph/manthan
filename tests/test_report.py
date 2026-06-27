from pathlib import Path
import pytest
from manthan.model import load_capability_model
from manthan.sidecar import load_sidecar
from manthan.storage import AssessmentSession, UserContext, Answer
from manthan.report import generate_markdown_report

MODEL_FIXTURE = Path(__file__).parent / "fixtures" / "minimal_model.yaml"
SIDECAR_FIXTURE = Path(__file__).parent / "fixtures" / "minimal_sidecar.yaml"


def make_session():
    from datetime import datetime, timezone
    return AssessmentSession(
        model_id="test_model",
        model_version="1.0",
        sidecar_path=str(SIDECAR_FIXTURE),
        user_context=UserContext(
            assessment_id="rpt001",
            timestamp=datetime.now(timezone.utc),
            alias="tester",
            role="Engineer",
        ),
        capability_scores={"test_cap_1": 80.0, "test_cap_2": 55.0},
        domain_scores={"test_domain": 67.5},
        overall_level="L1",
        level_description="L1: Level One",
        confidence="high",
    )


def test_report_contains_level(tmp_path):
    model = load_capability_model(MODEL_FIXTURE)
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    session = make_session()
    path = generate_markdown_report(session, model, sidecar, tmp_path)
    content = path.read_text()
    assert "L1" in content
    assert "Level One" in content


def test_report_contains_domain_score(tmp_path):
    model = load_capability_model(MODEL_FIXTURE)
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    session = make_session()
    path = generate_markdown_report(session, model, sidecar, tmp_path)
    content = path.read_text()
    assert "Test Domain" in content
    assert "68" in content  # 67.5 rounds to 68 with :.0f formatting


def test_report_contains_capabilities(tmp_path):
    model = load_capability_model(MODEL_FIXTURE)
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    session = make_session()
    path = generate_markdown_report(session, model, sidecar, tmp_path)
    content = path.read_text()
    assert "Test Capability 1" in content
    assert "Test Capability 2" in content
