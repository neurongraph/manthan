import pytest
from manthan.config import Config


def test_config_defaults(monkeypatch):
    # Force code defaults so the test is not affected by a local .env file
    monkeypatch.setenv("MANTHAN_CAPABILITY_MODEL", "models/agentic_sdlc.yaml")
    monkeypatch.setenv("MANTHAN_MODEL_SIDECAR", "models/agentic_sdlc.sidecar.yaml")
    monkeypatch.setenv("MANTHAN_OUTPUT_DIR", "outputs")
    monkeypatch.setenv("MANTHAN_OLLAMA_BASE_URL", "http://localhost:11434")
    monkeypatch.setenv("MANTHAN_OLLAMA_MODEL", "llama3.1")
    monkeypatch.setenv("MANTHAN_RESEARCH_ENABLED", "false")
    monkeypatch.setenv("MANTHAN_RESEARCH_API_KEY", "")
    cfg = Config()
    assert cfg.capability_model == "models/agentic_sdlc.yaml"
    assert cfg.model_sidecar == "models/agentic_sdlc.sidecar.yaml"
    assert cfg.output_dir == "outputs"
    assert cfg.ollama_base_url == "http://localhost:11434"
    assert cfg.ollama_model == "llama3.1"
    assert cfg.research_enabled is False
    assert cfg.research_api_key == ""


def test_config_env_override(monkeypatch):
    monkeypatch.setenv("MANTHAN_OLLAMA_MODEL", "mistral")
    cfg = Config()
    assert cfg.ollama_model == "mistral"


def test_config_paths(monkeypatch, tmp_path):
    monkeypatch.setenv("MANTHAN_OUTPUT_DIR", str(tmp_path / "my_outputs"))
    cfg = Config()
    assert cfg.output_dir_path.name == "my_outputs"
