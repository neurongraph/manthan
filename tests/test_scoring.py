from pathlib import Path
import pytest
from manthan.model import load_capability_model, Domain
from manthan.sidecar import load_sidecar, Question, QuestionOption
from manthan.scoring import (
    compute_capability_score,
    compute_domain_score,
    compute_overall_level,
    compute_confidence,
    generate_roadmap,
    RoadmapItem,
)
from manthan.storage import Answer

MODEL_FIXTURE = Path(__file__).parent / "fixtures" / "minimal_model.yaml"
SIDECAR_FIXTURE = Path(__file__).parent / "fixtures" / "minimal_sidecar.yaml"


def make_answer(q_id: str, cap_id: str, value, skipped: bool = False) -> Answer:
    return Answer(
        question_id=q_id,
        capability_id=cap_id,
        domain_id="test_domain",
        value=value,
        score=0.0,
        skipped=skipped,
    )


def test_single_choice_score():
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    questions = sidecar.questions["test_cap_2"]
    single_q = next(q for q in questions if q.type == "single_choice")
    answers = {single_q.id: make_answer(single_q.id, "test_cap_2", "tdd")}
    score = compute_capability_score("test_cap_2", answers, [single_q])
    assert score == 100.0


def test_single_choice_low_score():
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    questions = sidecar.questions["test_cap_2"]
    single_q = next(q for q in questions if q.type == "single_choice")
    answers = {single_q.id: make_answer(single_q.id, "test_cap_2", "manual")}
    score = compute_capability_score("test_cap_2", answers, [single_q])
    assert score == 20.0


def test_evidence_checklist_partial():
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    questions = sidecar.questions["test_cap_1"]
    checklist_q = next(q for q in questions if q.type == "evidence_checklist")
    answers = {checklist_q.id: make_answer(checklist_q.id, "test_cap_1", ["unit_tests"])}
    score = compute_capability_score("test_cap_1", answers, [checklist_q])
    assert score == 50.0


def test_evidence_checklist_all_selected():
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    questions = sidecar.questions["test_cap_1"]
    checklist_q = next(q for q in questions if q.type == "evidence_checklist")
    answers = {checklist_q.id: make_answer(checklist_q.id, "test_cap_1", ["unit_tests", "integration_tests"])}
    score = compute_capability_score("test_cap_1", answers, [checklist_q])
    assert score == 100.0


def test_skipped_question_scores_zero():
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    questions = sidecar.questions["test_cap_1"]
    q = questions[0]
    answers = {q.id: make_answer(q.id, "test_cap_1", None, skipped=True)}
    score = compute_capability_score("test_cap_1", answers, [q])
    assert score == 0.0


def test_unanswered_question_scores_zero():
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    questions = sidecar.questions["test_cap_1"]
    score = compute_capability_score("test_cap_1", {}, questions)
    assert score == 0.0


def test_two_question_average():
    q1 = Question(
        id="cap_q1", capability_id="cap", type="single_choice", prompt="Q1",
        options=[QuestionOption(id="high", text="High", score=80)],
    )
    q2 = Question(
        id="cap_q2", capability_id="cap", type="single_choice", prompt="Q2",
        options=[QuestionOption(id="low", text="Low", score=40)],
    )
    answers = {
        "cap_q1": make_answer("cap_q1", "cap", "high"),
        "cap_q2": make_answer("cap_q2", "cap", "low"),
    }
    score = compute_capability_score("cap", answers, [q1, q2])
    assert score == 60.0


def test_domain_score_equal_weights():
    domain = Domain(
        id="d1", name="D1", description="", primary_concern="",
        capabilities=["c1", "c2", "c3"]
    )
    cap_scores = {"c1": 90.0, "c2": 60.0, "c3": 30.0}
    score = compute_domain_score(domain, cap_scores)
    assert score == 60.0


def test_domain_score_empty_caps():
    domain = Domain(id="d1", name="D1", description="", primary_concern="", capabilities=[])
    assert compute_domain_score(domain, {}) == 0.0


def test_compute_overall_level_qualifies():
    model = load_capability_model(MODEL_FIXTURE)
    cap_scores = {"test_cap_1": 80.0, "test_cap_2": 75.0}
    level_id, description = compute_overall_level(model, cap_scores)
    assert level_id == "L1"


def test_compute_overall_level_below():
    model = load_capability_model(MODEL_FIXTURE)
    cap_scores = {"test_cap_1": 50.0, "test_cap_2": 40.0}
    level_id, description = compute_overall_level(model, cap_scores)
    assert level_id != "L1"


def test_confidence_high_all_answered():
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    all_questions = [q for qs in sidecar.questions.values() for q in qs]
    answers = {q.id: make_answer(q.id, q.capability_id, "anything") for q in all_questions}
    confidence = compute_confidence(all_questions, answers)
    assert confidence == "high"


def test_confidence_low_none_answered():
    sidecar = load_sidecar(SIDECAR_FIXTURE)
    all_questions = [q for qs in sidecar.questions.values() for q in qs]
    confidence = compute_confidence(all_questions, {})
    assert confidence == "low"
