# Manthan — task runner
# Install: brew install just

# Default: list all recipes
default:
    @just --list

# Run the TUI assessment
run:
    uv run manthan

# Run the prepare phase (generates sidecar via Ollama)
prepare:
    uv run manthan --prepare

# Run prepare with web research enabled (requires MANTHAN_RESEARCH_API_KEY in .env)
prepare-with-research:
    MANTHAN_RESEARCH_ENABLED=true uv run manthan --prepare

# Re-generate sidecar from scratch, ignoring any existing checkpoint
prepare-force:
    uv run manthan --prepare --force

# Run all tests
test:
    uv run pytest tests/ -v

# Run tests quietly (summary only)
test-quiet:
    uv run pytest tests/ -q

# Install dependencies
install:
    uv sync

# Install dev dependencies
install-dev:
    uv sync --group dev

# Copy .env.example to .env if .env doesn't exist
init-env:
    @test -f .env && echo ".env already exists" || (cp .env.example .env && echo "Created .env from .env.example")

# Show current config (reads from .env)
config:
    uv run python -c 'from manthan.config import Config; c = Config(); print(c.model_dump_json(indent=2))'

# Check that Ollama is reachable and the configured model is available
check-ollama:
    uv run python scripts/check_ollama.py

# Clean generated sidecar (forces regeneration on next prepare)
clean-sidecar:
    rm -f models/agentic_sdlc.sidecar.yaml
    @echo "Sidecar removed — run 'just prepare' to regenerate"

# Clean output files
clean-outputs:
    rm -rf outputs/
    @echo "Outputs directory removed"
