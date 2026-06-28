from __future__ import annotations
import sys
import textwrap
from datetime import datetime, timezone
from pathlib import Path

import yaml
from loguru import logger

from manthan.config import Config
from manthan.model import CapabilityModel, Domain, Capability, load_capability_model
from manthan.research import ResearchClient, ResearchError, SearchResult
from manthan.sidecar import (
    CapabilityModelSidecar,
    CapabilityHelper,
    CoachingNote,
    DomainPrimer,
    Question,
    QuestionOption,
    load_sidecar,
    validate_sidecar_compatibility,
)
from manthan.ollama_client import OllamaClient, OllamaError


def _primer_prompt(
    model: CapabilityModel,
    domain: Domain,
    capabilities: list[Capability],
    research_context: str = "",
) -> str:
    cap_lines = "\n".join(
        f"  - {cap.name}: {cap.description}" for cap in capabilities
    )
    research_block = f"\n{research_context}\n" if research_context else ""
    return textwrap.dedent(f"""
        You are writing educational content for an AI engineering maturity assessment tool.

        Capability Model: {model.name} v{model.version}
        Domain: {domain.name}
        Domain Description: {domain.description}
        Primary Concern: {domain.primary_concern}
        Capabilities in this domain:
        {cap_lines}
        {research_block}
        Write a concise domain primer in valid YAML. Do NOT include markdown code fences.
        Keep each prose section under 60 words. Respond ONLY with this YAML structure:

        what_it_means: |
          [2-3 sentences: what this domain covers in practice]
        why_it_matters: |
          [2-3 sentences: why this domain matters in AI maturity progression]
        examples:
          - "[concrete example 1]"
          - "[concrete example 2]"
          - "[concrete example 3]"
        deeper_explanation: |
          [3-4 sentences: deeper context for curious readers]
    """).strip()


def _helper_prompt(
    model: CapabilityModel,
    domain: Domain,
    cap: Capability,
    research_context: str = "",
) -> str:
    expectations = "\n".join(
        f"  {level}: {label}" for level, label in cap.level_expectations.items()
    )
    research_block = f"\n{research_context}\n" if research_context else ""
    return textwrap.dedent(f"""
        You are writing educational coaching content for an AI engineering maturity assessment tool.

        Capability Model: {model.name} v{model.version}
        Domain: {domain.name}
        Capability: {cap.name}
        Description: {cap.description}
        Examples from model: {", ".join(cap.examples)}
        Level Expectations:
        {expectations}
        {research_block}
        Write capability coaching content in valid YAML. Do NOT include markdown code fences.
        Keep each prose section under 50 words. Respond ONLY with this YAML structure:

        helper_text: |
          [2-3 sentences introducing this capability and why it is assessed]
        coaching:
          low: |
            [1-2 sentences for score below 40: acknowledge starting point, suggest first step]
          emerging: |
            [1-2 sentences for score 40-69: recognize progress, identify the key gap]
          competent: |
            [1-2 sentences for score 70-84: affirm competence, suggest depth]
          strong: |
            [1-2 sentences for score 85+: affirm strength, suggest mastery extension]
        roadmap_guidance: |
          [3-4 sentences: specific practices, artifacts, and exercises to improve this capability]
    """).strip()


def _question_prompt(
    model: CapabilityModel,
    domain: Domain,
    cap: Capability,
    research_context: str = "",
) -> str:
    expectations = ", ".join(
        f"{level}={label}" for level, label in cap.level_expectations.items()
    )
    research_block = f"\n{research_context}\n" if research_context else ""
    return textwrap.dedent(f"""
        You are generating evidence-based assessment questions for an AI engineering maturity tool.

        Capability: {cap.name}
        Description: {cap.description}
        Examples: {", ".join(cap.examples)}
        Level Expectations: {expectations}
        {research_block}
        Generate exactly 2 evidence-based questions. Rules:
        1. Do NOT ask "how good are you at X" — ask about actual practices and artifacts
        2. Question 1 MUST be type evidence_checklist or multi_select
        3. Question 2 MUST be type scenario_choice or frequency_scale
        4. For evidence_checklist/multi_select: option scores must SUM TO EXACTLY 100 across all options
        5. For scenario_choice: use exactly 4 options with scores 0, 25, 60, 90 (one each)
        6. For frequency_scale: use exactly 5 options with scores 0, 20, 40, 70, 100 (one each)
        7. All option IDs must be lowercase with underscores only, no spaces

        Respond ONLY with valid YAML (no markdown fences):

        q1:
          id: "{cap.id}_q1"
          capability_id: "{cap.id}"
          type: evidence_checklist
          prompt: "[evidence-based question text]"
          help_text: "[context or guidance for the assessee]"
          options:
            - id: "[option_id]"
              text: "[option text]"
              score: N
        q2:
          id: "{cap.id}_q2"
          capability_id: "{cap.id}"
          type: scenario_choice
          prompt: "[realistic engineering scenario question]"
          help_text: "[context for the assessee]"
          options:
            - id: "[option_id]"
              text: "[behavior description]"
              score: N
    """).strip()


def _parse_yaml_response(response: str, context: str) -> dict:
    """Strip any accidental markdown fences and parse YAML."""
    cleaned = response.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        cleaned = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    try:
        result = yaml.safe_load(cleaned)
        if not isinstance(result, dict):
            raise ValueError(f"Expected dict, got {type(result).__name__}")
        return result
    except Exception as e:
        raise ValueError(f"Failed to parse YAML for {context}: {e}\n\nRaw response:\n{cleaned}") from e


def _generate_domain_primer(
    client: OllamaClient,
    model: CapabilityModel,
    domain: Domain,
    capabilities: list[Capability],
    research_results: list[SearchResult] | None = None,
) -> DomainPrimer:
    research_context = ""
    if research_results:
        research_context = ResearchClient.format_snippets(research_results)

    prompt = _primer_prompt(model, domain, capabilities, research_context)
    for attempt in range(2):
        response = client.generate(prompt)
        try:
            data = _parse_yaml_response(response, f"primer for domain '{domain.id}'")
            return DomainPrimer(
                domain_id=domain.id,
                what_it_means=data["what_it_means"],
                why_it_matters=data["why_it_matters"],
                examples=data["examples"],
                deeper_explanation=data.get("deeper_explanation", ""),
            )
        except (ValueError, KeyError) as e:
            if attempt == 0:
                print(f"  [retry] Primer parse failed for {domain.id}: {e}")
            else:
                raise


def _generate_capability_helper(
    client: OllamaClient,
    model: CapabilityModel,
    domain: Domain,
    cap: Capability,
    research_results: list[SearchResult] | None = None,
) -> CapabilityHelper:
    research_context = ""
    citations: list[str] = []
    research_notes: list[str] = []
    if research_results:
        research_context = ResearchClient.format_snippets(research_results)
        citations = [r.url for r in research_results if r.url]
        research_notes = [r.snippet for r in research_results if r.snippet]

    prompt = _helper_prompt(model, domain, cap, research_context)
    for attempt in range(2):
        response = client.generate(prompt)
        try:
            data = _parse_yaml_response(response, f"helper for capability '{cap.id}'")
            coaching_data = data["coaching"]
            return CapabilityHelper(
                capability_id=cap.id,
                helper_text=data["helper_text"],
                coaching=CoachingNote(
                    low=coaching_data["low"],
                    emerging=coaching_data["emerging"],
                    competent=coaching_data["competent"],
                    strong=coaching_data["strong"],
                ),
                roadmap_guidance=data["roadmap_guidance"],
                research_notes=research_notes,
                citations=citations,
            )
        except (ValueError, KeyError) as e:
            if attempt == 0:
                print(f"  [retry] Helper parse failed for {cap.id}: {e}")
            else:
                raise


def _generate_questions(
    client: OllamaClient,
    model: CapabilityModel,
    domain: Domain,
    cap: Capability,
    research_results: list[SearchResult] | None = None,
) -> list[Question]:
    research_context = ""
    if research_results:
        research_context = ResearchClient.format_snippets(research_results)

    prompt = _question_prompt(model, domain, cap, research_context)
    for attempt in range(2):
        response = client.generate(prompt)
        try:
            data = _parse_yaml_response(response, f"questions for capability '{cap.id}'")
            questions = []
            for key in ("q1", "q2"):
                qdata = data[key]
                questions.append(Question(
                    id=qdata["id"],
                    capability_id=qdata["capability_id"],
                    type=qdata["type"],
                    prompt=qdata["prompt"],
                    help_text=qdata.get("help_text", ""),
                    options=[
                        QuestionOption(id=o["id"], text=o["text"], score=o["score"])
                        for o in qdata.get("options", [])
                    ],
                ))
            return questions
        except (ValueError, KeyError) as e:
            if attempt == 0:
                print(f"  [retry] Question parse failed for {cap.id}: {e}")
            else:
                raise


def _save_sidecar(sidecar: CapabilityModelSidecar, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    data = sidecar.model_dump(mode="json")
    with tmp.open("w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, sort_keys=False, default_flow_style=False)
    tmp.rename(path)


def _load_checkpoint(
    path: Path,
    model_id: str,
    version: str,
) -> tuple[dict[str, DomainPrimer], dict[str, CapabilityHelper], dict[str, list[Question]]]:
    """Load an existing partial sidecar if it matches model_id and version."""
    if not path.exists():
        return {}, {}, {}
    try:
        existing = load_sidecar(path)
        if existing.model_id != model_id or existing.model_version != version:
            print(f"  [checkpoint] Existing sidecar is for a different model/version — ignoring")
            return {}, {}, {}
        return (
            dict(existing.domain_primers),
            dict(existing.capability_helpers),
            dict(existing.questions),
        )
    except Exception as e:
        print(f"  [checkpoint] Could not load existing sidecar ({e}) — starting fresh")
        return {}, {}, {}


def _build_sidecar(
    config: Config,
    model: CapabilityModel,
    domain_primers: dict[str, DomainPrimer],
    capability_helpers: dict[str, CapabilityHelper],
    questions: dict[str, list[Question]],
) -> CapabilityModelSidecar:
    return CapabilityModelSidecar(
        model_id=model.model_id,
        model_version=model.version,
        generated_at=datetime.now(timezone.utc),
        generator_model=config.ollama_model,
        domain_primers=domain_primers,
        capability_helpers=capability_helpers,
        questions=questions,
    )


def _check_ollama(config: Config) -> OllamaClient:
    client = OllamaClient(config.ollama_base_url, config.ollama_model)
    if not client.check_health():
        print(f"ERROR: Ollama is not reachable at {config.ollama_base_url}")
        print("Start Ollama with: ollama serve")
        sys.exit(1)
    if not client.model_available():
        print(f"ERROR: Model '{config.ollama_model}' is not available in Ollama.")
        print(f"Pull it with: ollama pull {config.ollama_model}")
        sys.exit(1)
    return client


def _init_research(config: Config) -> ResearchClient | None:
    if not config.research_enabled:
        return None
    try:
        return ResearchClient(
            provider=config.research_provider,
            api_key=config.research_api_key,
            max_sources=config.research_max_sources,
        )
    except ResearchError as e:
        print(f"ERROR: Research setup failed: {e}")
        sys.exit(1)


def _setup_prepare_logging() -> Path:
    """Add a DEBUG file sink for this prepare run. Returns the log path."""
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    log_path = Path("logs") / f"prepare-{timestamp}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger.remove()  # drop default stderr sink
    logger.add(
        log_path,
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level:<8} | {message}",
        encoding="utf-8",
        enqueue=False,
    )
    return log_path


def run_prepare(force: bool = False) -> None:
    config = Config()

    log_path = _setup_prepare_logging()
    logger.info("Prepare run started (force={})", force)

    print("Manthan — Prepare Phase")
    print("=" * 40)

    # Load and validate capability model
    print(f"\nLoading capability model: {config.capability_model_path}")
    try:
        model = load_capability_model(config.capability_model_path)
    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
    print(f"  Model: {model.name} v{model.version}")
    print(f"  Domains: {len(model.domains)}, Capabilities: {len(model.capabilities)}")

    # Resume from checkpoint unless --force
    sidecar_path = config.model_sidecar_path
    if force:
        domain_primers: dict[str, DomainPrimer] = {}
        capability_helpers: dict[str, CapabilityHelper] = {}
        questions: dict[str, list[Question]] = {}
        print("\nForce mode — ignoring existing checkpoint")
    else:
        domain_primers, capability_helpers, questions = _load_checkpoint(
            sidecar_path, model.model_id, model.version
        )
        already_done = len(capability_helpers)
        total_caps = len(model.capabilities)
        if already_done:
            print(f"\nResuming from checkpoint: {already_done}/{total_caps} capabilities already done")
        else:
            print(f"\nStarting fresh: {total_caps} capabilities to generate")

    # Check Ollama
    print(f"\nChecking Ollama at {config.ollama_base_url}...")
    client = _check_ollama(config)
    print(f"  Model available: {config.ollama_model}")

    # Init research client (optional)
    researcher = _init_research(config)
    if researcher:
        print(f"\nResearch enabled via {config.research_provider} (max {config.research_max_sources} sources per search)")
    else:
        print("\nResearch disabled — set MANTHAN_RESEARCH_ENABLED=true and MANTHAN_RESEARCH_API_KEY to enable")

    # Generate sidecar content
    with client:
        research_ctx = researcher.__enter__() if researcher else None
        try:
            for domain in model.domains:
                domain_caps = model.capabilities_for_domain(domain.id)
                print(f"\n[Domain] {domain.name}")

                # Domain-level research
                domain_results: list[SearchResult] = []
                if research_ctx:
                    print("  Fetching domain research...")
                    try:
                        domain_results = research_ctx.search_domain(domain)
                        print(f"    Found {len(domain_results)} sources")
                    except ResearchError as e:
                        print(f"  [warn] Domain research failed: {e}")

                print("  Generating domain primer...")
                if domain.id in domain_primers:
                    print("    [skip] Already in checkpoint")
                else:
                    domain_primers[domain.id] = _generate_domain_primer(
                        client, model, domain, domain_caps,
                        research_results=domain_results or None,
                    )
                    _save_sidecar(_build_sidecar(config, model, domain_primers, capability_helpers, questions), sidecar_path)

                for cap in domain_caps:
                    if cap.id in capability_helpers:
                        print(f"  [Capability] {cap.name} — [skip] Already in checkpoint")
                        continue
                    print(f"  [Capability] {cap.name}")

                    # Capability-level research
                    cap_results: list[SearchResult] = []
                    if research_ctx:
                        print(f"    Fetching capability research...")
                        try:
                            cap_results = research_ctx.search_capability(cap)
                            print(f"      Found {len(cap_results)} sources")
                        except ResearchError as e:
                            print(f"    [warn] Capability research failed: {e}")

                    print(f"    Generating helper text...")
                    capability_helpers[cap.id] = _generate_capability_helper(
                        client, model, domain, cap,
                        research_results=cap_results or None,
                    )
                    print(f"    Generating questions...")
                    questions[cap.id] = _generate_questions(
                        client, model, domain, cap,
                        research_results=cap_results or None,
                    )
                    _save_sidecar(_build_sidecar(config, model, domain_primers, capability_helpers, questions), sidecar_path)
        finally:
            if researcher:
                researcher.__exit__(None, None, None)

    # Assemble final sidecar
    sidecar = _build_sidecar(config, model, domain_primers, capability_helpers, questions)

    # Validate coverage
    all_cap_ids = model.all_capability_ids()
    errors = validate_sidecar_compatibility(sidecar, model.model_id, model.version, all_cap_ids)
    if errors:
        print("\nERROR: Sidecar validation failed:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    # Save
    print(f"\nSaving sidecar to: {sidecar_path}")
    _save_sidecar(sidecar, sidecar_path)

    print("\nAuthor review summary:")
    print(f"  Domain primers generated: {len(domain_primers)}")
    print(f"  Capability helpers generated: {len(capability_helpers)}")
    total_questions = sum(len(qs) for qs in questions.values())
    print(f"  Questions generated: {total_questions}")
    if researcher:
        cited = sum(1 for h in capability_helpers.values() if h.citations)
        print(f"  Capabilities with web citations: {cited}/{len(capability_helpers)}")
    print(f"\nReview and edit the sidecar at: {sidecar_path}")
    print("Re-run `uv run manthan --prepare` to regenerate if needed.")
    logger.info("Prepare run complete")
    print(f"\nVerbose log (prompts + responses): {log_path}")
    print("\nPrepare phase complete.")
