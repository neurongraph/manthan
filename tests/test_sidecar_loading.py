from pathlib import Path
import pytest
from manthan.sidecar import load_sidecar, validate_sidecar_compatibility

FIXTURE = Path(__file__).parent / "fixtures" / "minimal_sidecar.yaml"


def test_load_minimal_sidecar():
    sidecar = load_sidecar(FIXTURE)
    assert sidecar.model_id == "test_model"
    assert sidecar.model_version == "1.0"
    assert sidecar.generator_model == "test"


def test_sidecar_has_domain_primer():
    sidecar = load_sidecar(FIXTURE)
    assert "test_domain" in sidecar.domain_primers
    primer = sidecar.domain_primers["test_domain"]
    assert primer.what_it_means != ""
    assert len(primer.examples) >= 1


def test_sidecar_has_capability_helpers():
    sidecar = load_sidecar(FIXTURE)
    assert "test_cap_1" in sidecar.capability_helpers
    helper = sidecar.capability_helpers["test_cap_1"]
    assert helper.coaching.low != ""
    assert helper.coaching.strong != ""


def test_sidecar_has_questions():
    sidecar = load_sidecar(FIXTURE)
    assert "test_cap_1" in sidecar.questions
    questions = sidecar.questions["test_cap_1"]
    assert len(questions) == 2


def test_covers_capability_true():
    sidecar = load_sidecar(FIXTURE)
    assert sidecar.covers_capability("test_cap_1") is True


def test_covers_capability_false():
    sidecar = load_sidecar(FIXTURE)
    assert sidecar.covers_capability("nonexistent_cap") is False


def test_missing_capabilities_empty_when_all_covered():
    sidecar = load_sidecar(FIXTURE)
    missing = sidecar.missing_capabilities(["test_cap_1", "test_cap_2"])
    assert missing == []


def test_missing_capabilities_detects_gaps():
    sidecar = load_sidecar(FIXTURE)
    missing = sidecar.missing_capabilities(["test_cap_1", "test_cap_2", "missing_cap"])
    assert "missing_cap" in missing


def test_validate_compatible():
    sidecar = load_sidecar(FIXTURE)
    errors = validate_sidecar_compatibility(
        sidecar, "test_model", "1.0", ["test_cap_1", "test_cap_2"]
    )
    assert errors == []


def test_validate_wrong_model_id():
    sidecar = load_sidecar(FIXTURE)
    errors = validate_sidecar_compatibility(
        sidecar, "other_model", "1.0", ["test_cap_1", "test_cap_2"]
    )
    assert any("model_id" in e for e in errors)


def test_validate_wrong_version():
    sidecar = load_sidecar(FIXTURE)
    errors = validate_sidecar_compatibility(
        sidecar, "test_model", "2.0", ["test_cap_1", "test_cap_2"]
    )
    assert any("model_version" in e for e in errors)


def test_validate_missing_capability():
    sidecar = load_sidecar(FIXTURE)
    errors = validate_sidecar_compatibility(
        sidecar, "test_model", "1.0", ["test_cap_1", "test_cap_2", "extra_cap"]
    )
    assert any("extra_cap" in e for e in errors)


def test_load_missing_sidecar_raises():
    with pytest.raises(FileNotFoundError):
        load_sidecar(Path("nonexistent.sidecar.yaml"))
