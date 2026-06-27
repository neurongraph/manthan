from pathlib import Path
import pytest
from pydantic import ValidationError
from manthan.model import load_capability_model, CapabilityModel

FIXTURE = Path(__file__).parent / "fixtures" / "minimal_model.yaml"
FULL_MODEL = Path(__file__).parent.parent / "models" / "agentic_sdlc.yaml"


def test_load_minimal_model():
    model = load_capability_model(FIXTURE)
    assert model.model_id == "test_model"
    assert model.version == "1.0"


def test_model_has_correct_level_count():
    model = load_capability_model(FIXTURE)
    assert len(model.levels) == 1
    assert "L1" in model.levels


def test_model_level_order():
    model = load_capability_model(FIXTURE)
    assert model.level_order == ["L1"]


def test_model_has_two_capabilities():
    model = load_capability_model(FIXTURE)
    assert len(model.capabilities) == 2


def test_get_capability_found():
    model = load_capability_model(FIXTURE)
    cap = model.get_capability("test_cap_1")
    assert cap is not None
    assert cap.name == "Test Capability 1"


def test_get_capability_not_found():
    model = load_capability_model(FIXTURE)
    assert model.get_capability("nonexistent") is None


def test_get_domain():
    model = load_capability_model(FIXTURE)
    domain = model.get_domain("test_domain")
    assert domain is not None
    assert domain.primary_concern == "How do I test?"


def test_capabilities_for_domain_ordered():
    model = load_capability_model(FIXTURE)
    caps = model.capabilities_for_domain("test_domain")
    assert len(caps) == 2
    assert caps[0].id == "test_cap_1"
    assert caps[1].id == "test_cap_2"


def test_capabilities_for_unknown_domain():
    model = load_capability_model(FIXTURE)
    assert model.capabilities_for_domain("unknown") == []


def test_all_capability_ids():
    model = load_capability_model(FIXTURE)
    ids = model.all_capability_ids()
    assert "test_cap_1" in ids
    assert "test_cap_2" in ids


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_capability_model(Path("nonexistent.yaml"))


def test_load_full_agentic_sdlc_model():
    if not FULL_MODEL.exists():
        pytest.skip("agentic_sdlc.yaml not yet created")
    model = load_capability_model(FULL_MODEL)
    assert model.model_id == "agentic_sdlc"
    assert len(model.domains) == 5
    assert len(model.capabilities) == 23
    assert model.level_order == ["L1", "L2", "L3", "L4", "L5"]


def test_full_model_all_domain_caps_defined():
    if not FULL_MODEL.exists():
        pytest.skip("agentic_sdlc.yaml not yet created")
    model = load_capability_model(FULL_MODEL)
    cap_ids = {c.id for c in model.capabilities}
    for domain in model.domains:
        for cap_id in domain.capabilities:
            assert cap_id in cap_ids, f"Domain '{domain.id}' references undefined capability: {cap_id}"
