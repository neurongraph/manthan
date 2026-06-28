from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MANTHAN_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    capability_model: str
    model_sidecar: str = ""  # empty = auto-derived: same directory as model, with .sidecar.yaml suffix
    output_dir: str = "outputs"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"
    research_enabled: bool = False
    research_api_key: str = ""
    research_provider: str = "tavily"
    research_max_sources: int = 5
    research_require_citations: bool = True
    final_research_enabled: bool = False

    @property
    def capability_model_path(self) -> Path:
        return Path(self.capability_model)

    @property
    def model_sidecar_path(self) -> Path:
        if self.model_sidecar:
            return Path(self.model_sidecar)
        p = Path(self.capability_model)
        return p.with_name(p.stem + ".sidecar.yaml")

    @property
    def output_dir_path(self) -> Path:
        return Path(self.output_dir)
