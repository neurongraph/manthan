# Manthan Specification

## 1. Product Summary

**Manthan** is a local-first, terminal-based self-assessment and learning app for individual software engineers. It helps a user assess where she currently stands in a configured capability model, understand the concepts behind each capability, and leave with a practical learning roadmap.

The app is evidence-based rather than opinion-based. It asks the user about concrete practices, artifacts, behaviors, and examples from her own work. It then computes a deterministic maturity profile using the levels and expectations defined by the selected capability model. A local Ollama-powered LLM explains the result, teaches the relevant concepts, and generates a personalized development roadmap.

The first version is a static local Python app. The only manual prerequisite should be `uv`; the app should drive the rest of setup.

## 2. Goals

1. Help an individual software engineer identify her current maturity level according to the configured capability model.
2. Assess capability at the level of specific capabilities, not only broad domains.
3. Teach the meaning of each domain and capability before asking questions.
4. Provide deeper learning guidance after the assessment, based on identified gaps.
5. Produce outputs that can later be accumulated into team-level aggregate analysis.
6. Run locally with local files and a local Ollama model.

## 3. Non-Goals for V1

1. No hosted web app.
2. No authentication.
3. No central database.
4. No team dashboard inside the first version.
5. No manager assessment flow.
6. No certification or pass/fail language.
7. No LLM-only scoring; the LLM may explain and coach, but scoring must be deterministic.

## 4. Target User

The primary user is an individual software engineer who wants to understand her AI engineering maturity and the next capabilities she should build.

The tone should be professional, reflective, and coaching-oriented. The experience should feel like a thoughtful capability conversation, not an exam.

## 5. Capability Model Independence

Manthan must not hard-code the Agentic SDLC capability matrix, its L1-L5 levels, its domains, or its capabilities in app logic. The app must be driven by an external capability definition file selected through environment configuration.

The Agentic SDLC Capability Matrix from `Agentic_SDLC_Presentation_v6.html` should be treated as the first bundled example model. It is important because it defines the initial content for Manthan, but the app should be able to assess any compatible model with different levels, domains, capabilities, descriptions, examples, and scoring guidance.

For the first example model, the app should represent these five domains:

1. **AI Usage**: interacting effectively with AI.
2. **Agent Engineering**: authoring specialized AI workers.
3. **Workflow Automation**: coordinating agents to deliver software outcomes.
4. **AI Systems Architecture**: building enterprise context, retrieval, memory, and agent runtime architecture.
5. **Agentic SDLC**: collaborative AI-native engineering at scale.

Note: the HTML presentation includes **Agent Harness Design** under AI Systems Architecture. The first example capability model file should include it, even if other companion notes omit it.

## 6. Capability Model

The app should load the selected capability model from a structured local file, preferably YAML or JSON. The model path should come from `.env`.

The capability definition file should contain source-authored material:

1. Model ID.
2. Model name.
3. Model version.
4. Level definitions.
5. Domain definitions.
6. Capability names.
7. Capability descriptions.
8. Examples and hints.
9. Level expectations for each capability.

The capability definition file should not be required to contain assessment questions or coaching copy. Those may be generated into a sidecar file during the author-only prepare phase.

The capability definition file is the authoritative curriculum boundary. Primers, questions, scoring guidance, coaching notes, and roadmap guidance must stay within the scope of the capability names, descriptions, examples, and hints supplied by the model author. External research may enrich freshness, examples, and references, but it must not redefine the capability model or add unstated capabilities.

### 6.1 First Example: Agentic SDLC Domains and Capabilities

#### Domain 1: AI Usage

Capabilities:

1. Prompt Engineering
2. Response Structuring
3. Context Assembly
4. Output Evaluation

Primary concern: How do I interact effectively with AI?

#### Domain 2: Agent Engineering

Capabilities:

1. Agent Instructions
2. Tool Calling
3. Structured Generation
4. Agent State Management

Primary concern: How do I build an AI worker?

#### Domain 3: Workflow Automation

Capabilities:

1. Workflow Design
2. Workflow Contracts
3. Workflow Context Management
4. Human-in-the-Loop Design
5. Exception & Recovery Design

Primary concern: How do I coordinate AI workers to deliver a software outcome?

#### Domain 4: AI Systems Architecture

Capabilities:

1. Context Architecture
2. Knowledge Architecture
3. Retrieval Design
4. Context & Memory Management
5. Agent Harness Design

Primary concern: How do I design the system that supplies context, knowledge, memory, retrieval, and runtime support to AI agents?

#### Domain 5: Agentic SDLC

Capabilities:

1. Specification-Driven Engineering
2. Human-Agent Collaboration Design
3. Agentic Process Design
4. AI-Native Delivery Model
5. Engineering Operating Model Transformation

Primary concern: How do I work in an AI-native engineering delivery model?

## 7. Expected Level Coverage

The selected capability model defines its own levels and expected coverage. The app must not assume fixed names such as L1, L2, L3, L4, or L5.

The first Agentic SDLC example model distinguishes between:

1. **Core competency**: expected as a primary skill at that level.
2. **Emerging / working knowledge**: expected as supporting knowledge at that level.
3. **Not expected**: not required for that level.

The model file should encode these expectations explicitly, rather than hard-coding them in UI logic or in the spec.

Suggested representation:

```yaml
levels:
  L1:
    name: AI Usage
  L2:
    name: Agent Engineering
  L3:
    name: Workflow Automation
  L4:
    name: AI Systems Architecture
  L5:
    name: Agentic SDLC

expectations:
  prompt_engineering:
    L1: core
    L2: emerging
  context_architecture:
    L3: emerging
    L4: core
    L5: emerging
```

Other capability models may define different level IDs, names, ordering, and expectation labels. The scoring engine should read those definitions from the model file.

## 8. Assessment Philosophy

The assessment should ask for evidence of practice. It should avoid asking users to merely rate themselves.

Weak question:

> Are you good at prompt engineering?

Preferred evidence-based question:

> Which of the following do you regularly include when asking AI to perform engineering work?
> Role, task decomposition, acceptance criteria, examples, constraints, expected output format, review criteria.

The app may still ask confidence or frequency questions, but those should not dominate the score.

## 9. Question Types

V1 should support these question types:

1. **Single choice**: choose one answer.
2. **Multiple choice**: select all practices or artifacts that apply.
3. **Frequency scale**: never, rarely, sometimes, often, routinely.
4. **Evidence checklist**: select concrete artifacts the user has created or used.
5. **Scenario choice**: choose the closest behavior in a realistic engineering situation.
6. **Optional free text**: collect examples, but do not require free text for scoring in V1.

Free text may be used by Ollama to personalize coaching, but the deterministic score should not depend on LLM interpretation in V1.

## 10. Assessment Flow

Manthan has one assessment mode in V1. The intended experience is a coach-led conversation lasting about 60 minutes, including reading short primers and answering two scored questions per capability.

The assessment flow is for the assessee. Capability preparation is not part of the normal assessment flow.

### 10.1 Start Screen

The app introduces Manthan, clarifies that it is a self-assessment and learning tool, and explains that results are stored locally.

The user can:

1. Start a new assessment.
2. Resume an incomplete assessment.
3. View previous reports.
4. Configure Ollama model settings.
5. Export prior results.

### 10.2 User Context

Before the capability questions, collect lightweight metadata:

1. Name or alias.
2. Role.
3. Years of software engineering experience.
4. Current AI usage frequency.
5. Primary programming or engineering context.
6. Whether the user wants examples tailored to application engineering, architecture, platform engineering, data engineering, QA, or another context.

This metadata should be optional except for an assessment ID and timestamp.

### 10.3 Capability Package Check

Before an assessment starts, Manthan should verify that the selected capability model and its sidecar file are both available and compatible.

The assessment-time package check should:

1. Load and validate the capability definition file configured in `.env`.
2. Check whether a matching sidecar file already exists for the model ID and version.
3. Verify that the sidecar covers every assessable capability in the selected model.
4. Stop with a clear message if the sidecar is missing, invalid, or incompatible.

The app must not generate a sidecar during the normal assessment flow. The sidecar is expected to be prepared by the capability model author using the `--prepare` CLI flag and shipped with the capability model.

### 10.4 Prepare Phase

The prepare phase is an author workflow, accessed explicitly through:

```text
uv run manthan --prepare
```

The prepare phase generates or refreshes model-specific assessment and coaching assets.

The prepare flow should:

1. Load and validate the capability definition file configured in `.env`.
2. For each domain and capability, derive bounded research queries from the capability name, description, examples, and hints.
3. Use the configured research provider to retrieve current source material when research is enabled.
4. Summarize research notes with citations and discard anything outside the capability file's scope.
5. Ask the configured local Ollama model to generate helper content grounded in the capability file and the accepted research notes.
6. Save the generated helper content and research citations to a sidecar file.
7. Validate that the sidecar covers every assessable capability.
8. Allow the author to review, edit, regenerate, and revalidate the sidecar before shipping it.

The sidecar file should contain generated or curated app-support material:

1. Short domain primers.
2. Capability helper text.
3. Evidence-based assessment questions.
4. Answer options.
5. Suggested deterministic scoring mappings.
6. Coaching notes for low, emerging, competent, and strong scores.
7. Roadmap guidance.
8. Research notes and citations used during preparation.

Every assessable capability in the selected model must have matching assessment and coaching entries in the sidecar before an assessment starts. The sidecar file should be editable by a human. Once generated, the app should use the sidecar file deterministically and should not require Ollama to ask assessment questions.

Suggested sidecar naming:

```text
models/
  agentic_sdlc.yaml
  agentic_sdlc.sidecar.yaml
```

### 10.5 Research Grounding Contract

Research exists to keep primers, examples, questions, coaching, and roadmap guidance current. It does not own the model.

The prepare phase must follow these rules:

1. Treat the capability definition file as authoritative.
2. Generate research queries only from capability names, descriptions, examples, hints, and level expectations.
3. Prefer primary or authoritative sources where available.
4. Store source URLs, titles, retrieval dates, and short notes in the sidecar.
5. Reject source material that introduces concepts outside the capability's authored scope.
6. Require every generated primer and question to trace back to either the capability file or accepted research notes.
7. Mark generated content as needing author review when source confidence is low or sources disagree.

The sidecar should preserve provenance so an author can see why a primer, question, or coaching note was generated.

### 10.6 Domain Primer

Before each domain, show a short primer:

1. What the domain means.
2. Why it matters in the selected capability model's progression.
3. The capabilities in that domain.
4. Two or three concrete examples.

The primer should be concise in the TUI. It should come from the sidecar file when available, with an option to ask Ollama for a deeper explanation.

### 10.7 Capability Questions

For each capability, ask exactly two scored evidence-based questions in V1. This keeps the full assessment to roughly 60 minutes while still assessing every capability in the selected model.

The app should show progress across:

1. Current domain.
2. Current capability.
3. Overall assessment.

### 10.8 Domain Reflection

After a domain is complete, show:

1. A qualitative reflection.
2. Likely strengths.
3. Emerging concepts.
4. Potential gaps.
5. A short coaching note from the sidecar, optionally enhanced by Ollama from deterministic results.

Scores should remain hidden until the final results screen. The user can continue, review answers, or pause.

### 10.9 Final Results

After all domains are complete, show:

1. Overall maturity level using the selected model's level definitions.
2. Domain scores.
3. Per-capability scores.
4. Radar/spider chart across domains.
5. Strengths.
6. Gaps.
7. Recommended next level.
8. Learning roadmap.
9. Export options.

## 11. Scoring Model

### 11.1 Capability Score

Each capability receives a score from 0 to 100.

Each answer maps to a fixed score contribution. Multiple-choice evidence questions may award points for specific practices or artifacts. Scenario questions may map each option to a maturity signal.

Example:

```yaml
question:
  id: prompt_artifacts
  type: multi_select
  scoring:
    role: 10
    task_decomposition: 15
    examples: 10
    constraints: 15
    acceptance_criteria: 20
    output_format: 15
    review_criteria: 15
```

### 11.2 Domain Score

Domain score is the weighted average of capability scores within that domain.

Default V1 assumption: capabilities within a domain have equal weight unless the model file overrides weights.

### 11.3 Overall Level

Overall maturity level should be computed from both:

1. Domain scores.
2. Required capability expectations for each configured level.

Suggested rule:

1. A user qualifies for a level if she meets the minimum threshold for the core capabilities expected at that level.
2. Supporting or emerging capabilities can raise confidence but should not compensate for missing core capability unless the model file explicitly allows it.
3. Higher levels require sufficient grounding in prerequisite levels when the model defines prerequisites.

Suggested default thresholds:

1. Core competency threshold: 70.
2. Emerging / working knowledge threshold: 45.
3. Strong competency threshold: 85.

For the first Agentic SDLC model, suggested level qualification is:

1. **L1**: L1 core capabilities at or above 70.
2. **L2**: L2 core capabilities at or above 70, with L1 foundations at or above 70.
3. **L3**: L3 core capabilities at or above 70, with L1 and L2 foundations sufficient.
4. **L4**: L4 core capabilities at or above 70, with relevant L3 workflow foundations.
5. **L5**: L5 core capabilities at or above 70, with L3-L4 foundations sufficient.

If the user has uneven scores, the app should report the highest defensible level and describe the unevenness. For example:

> Overall maturity: L2 with strong L1 foundation and emerging L3 workflow capability.

For non-Agentic-SDLC models, the same pattern should use the configured level names and prerequisite rules from the model file.

### 11.4 Confidence

The app should compute a confidence indicator:

1. High: most questions answered, evidence is consistent.
2. Medium: some skipped questions or mixed signals.
3. Low: many skipped questions or contradictory answers.

Confidence should be reported separately from maturity level.

## 12. Learning Roadmap

The roadmap should be generated after deterministic scoring and organized by capability level, not by time horizon.

The roadmap should identify:

1. Current level.
2. Target next level.
3. Priority capabilities to improve.
4. Recommended practices.
5. Suggested artifacts to create.
6. Exercises.
7. Reading or concept topics.

For each relevant level, the roadmap should group guidance by capability:

1. Capabilities already strong at that level.
2. Capabilities that need reinforcement.
3. Capabilities that block progression to the next level.
4. Capabilities that are useful stretch areas.

Example roadmap item:

```text
Capability: Workflow Contracts
Why it matters: Workflow contracts make agent handoffs reliable.
Practice: Create a requirements.md template consumed by an implementation agent.
Artifact to produce: One contract with inputs, outputs, acceptance criteria, and failure handling.
```

Ollama may generate the prose for roadmap items, but it must be grounded in:

1. Capability definitions.
2. User answers.
3. Computed scores.
4. Gaps relative to the next level.
5. Accepted sidecar research notes.

When final-evaluation research is enabled, Manthan may refresh roadmap guidance using current web sources. This research must be scoped to the user's capability gaps and the selected capability model. It must not change raw scores, level qualification, or deterministic assessment results.

Final-evaluation research should:

1. Use capability IDs, capability descriptions, and gap categories as query inputs.
2. Avoid sending user identity, raw answers, or free-text examples to external services unless explicitly allowed.
3. Return citations used in the final report.
4. Clearly distinguish deterministic assessment results from research-enriched coaching.
5. Fall back to sidecar guidance when research is disabled or unavailable.

## 13. Ollama Usage

Ollama should be used for coaching and teaching, not for authoritative scoring.

### 13.1 Responsibilities

Ollama can:

1. Generate sidecar helper content during the author-only `--prepare` phase.
2. Explain a domain or capability in plain language.
3. Tailor examples to the user's role or engineering context.
4. Summarize domain-level strengths and gaps.
5. Generate a personalized learning roadmap.
6. Produce the narrative section of the downloadable report.

Ollama should not:

1. Decide raw scores.
2. Override deterministic level qualification.
3. Ask assessment questions at runtime.
4. Require network access.
5. Send assessment data to external APIs.

### 13.2 Setup

When Ollama is needed for `--prepare` or enhanced coaching, the app should:

1. Check whether Ollama is installed.
2. Check whether the Ollama service is reachable.
3. Check whether the configured model is available.
4. Provide clear local setup instructions if anything is missing.

The app should not assume a model is already pulled. It should offer commands the user can run, such as:

```text
ollama pull llama3.1
```

Default model should be configurable. Suggested defaults:

1. `llama3.1`
2. `mistral`
3. `qwen2.5`

The spec does not require the app to install Ollama automatically. The intended V1 behavior is that `uv` is the only required prerequisite to start the app; if Ollama is missing, Manthan should guide the user through local setup or continue in deterministic mode without LLM-enhanced coaching.

## 14. Research Provider Usage

Manthan may use a configured research provider during `--prepare` and, optionally, during final evaluation.

The research provider is responsible for retrieving current external information. It may require network access or an external tool call. The app should make that explicit through configuration and user-facing messages.

Research can be used for:

1. Current examples and references during sidecar preparation.
2. Validation that generated primers and questions reflect current terminology.
3. Research-enriched roadmap guidance after final scoring.
4. Citations in sidecar files and reports.

Research must not be used for:

1. Rewriting the capability model.
2. Adding new levels, domains, or capabilities.
3. Changing deterministic scores.
4. Overriding authored examples and hints.
5. Making uncited claims in generated primers, questions, or roadmap guidance.

Recommended `.env` keys:

```text
MANTHAN_RESEARCH_ENABLED=true
MANTHAN_RESEARCH_PROVIDER=web
MANTHAN_RESEARCH_MAX_SOURCES=5
MANTHAN_RESEARCH_REQUIRE_CITATIONS=true
MANTHAN_FINAL_RESEARCH_ENABLED=false
```

For V1, final-evaluation research should default to disabled unless explicitly enabled. The assessment should remain fully usable from the shipped sidecar.

## 15. TUI User Experience

Use Textual for the terminal interface.

### 15.1 Design Principles

1. Calm, professional, reflective.
2. Fast keyboard-first flow.
3. Clear progress and state.
4. Short explanations first, deeper explanations on demand.
5. No cluttered walls of text.
6. Always allow review before final submission.
7. Coach-led conversation rather than form-filling.
8. Hide numeric scores until the final results screen.
9. Keep the user oriented around "where we are, why this matters, and what comes next."

### 15.2 Screens

V1 screens:

1. Welcome
2. Setup check
3. User context
4. Assessment contract
5. Domain primer
6. Question screen
7. Domain reflection
8. Final results
9. Roadmap
10. Export
11. Previous assessments
12. Settings

### 15.3 Visual Components

Textual components should include:

1. Header with app name and current assessment status.
2. Progress bar.
3. Domain navigation indicator.
4. Question card.
5. Choice list or checkbox list.
6. Help panel for concept explanations.
7. Reflection panel for qualitative feedback.
8. Score table on final results only.
9. Radar chart preview or link to generated chart image.
10. Export confirmation.

### 15.4 Radar / Spider Chart

Since the app is terminal-based, V1 should generate the radar chart as an image file rather than trying to render a sophisticated chart directly in the terminal.

The final screen may show:

1. A text summary of domain scores.
2. A path to the generated chart image.
3. Optionally, a simple ASCII approximation.

Recommended implementation: use `matplotlib` to generate `radar_chart.png`.

## 16. Outputs

Each assessment should produce a local output folder.

Suggested folder structure:

```text
outputs/
  assessments/
    2026-06-27_1430_surjit/
      assessment.json
      answers.csv
      scores.csv
      scores.xlsx
      report.md
      report.html
      radar_chart.png
```

### 16.1 JSON Output

`assessment.json` should preserve the complete structured assessment:

1. App version.
2. Capability model ID.
3. Capability model version.
4. Sidecar file path.
5. Sidecar version or generated timestamp.
6. Timestamp.
7. User metadata.
8. Questions shown.
9. Answers.
10. Scores.
11. Overall level.
12. Confidence.
13. Roadmap.

### 16.2 CSV Output

`answers.csv` should support later aggregation:

Columns:

1. assessment_id
2. model_id
3. model_version
4. timestamp
5. user_alias
6. role
7. domain_id
8. domain_name
9. capability_id
10. capability_name
11. question_id
12. question_text
13. answer_value
14. score

`scores.csv` should support team-level rollups:

Columns:

1. assessment_id
2. model_id
3. model_version
4. timestamp
5. user_alias
6. role
7. domain_id
8. domain_name
9. capability_id
10. capability_name
11. capability_score
12. domain_score
13. overall_level
14. confidence

### 16.3 Excel Output

`scores.xlsx` should include:

1. Summary sheet.
2. Domain scores sheet.
3. Capability scores sheet.
4. Answers sheet.
5. Roadmap sheet.

### 16.4 Report

The report should be available as Markdown in V1. HTML export is desirable if easy.

Report sections:

1. Assessment summary.
2. Overall maturity level.
3. Domain score table.
4. Per-capability score table.
5. Radar chart.
6. Strengths.
7. Gaps.
8. Learning roadmap.
9. Notes on scoring interpretation.

## 17. Technical Architecture

### 17.1 Stack

Required:

1. Python
2. uv
3. Textual
4. Pydantic
5. PyYAML or JSON from the standard library
6. pandas
7. openpyxl
8. matplotlib
9. httpx or requests for local Ollama HTTP calls
10. python-dotenv for `.env` loading

Recommended package layout:

```text
manthan/
  pyproject.toml
  README.md
  specs.md
  .env.example
  models/
    agentic_sdlc.yaml
    agentic_sdlc.sidecar.yaml
  src/
    manthan/
      __init__.py
      app.py
      cli.py
      model.py
      sidecar.py
      scoring.py
      ollama_client.py
      report.py
      exports.py
      charts.py
      storage.py
      tui/
        screens.py
        widgets.py
  tests/
    test_scoring.py
    test_model_loading.py
    test_exports.py
```

### 17.2 Execution

The app should run with:

```text
uv run manthan
```

The author-only prepare phase should run with:

```text
uv run manthan --prepare
```

or during development:

```text
uv run python -m manthan
```

The repository should include a `pyproject.toml` with all dependencies so `uv` can create and manage the environment.

### 17.3 Local Storage

The app should write to a local `outputs/` directory by default.

Configuration should be read from `.env`, with sensible defaults from `.env.example`.

Required or recommended `.env` keys:

```text
MANTHAN_CAPABILITY_MODEL=models/agentic_sdlc.yaml
MANTHAN_MODEL_SIDECAR=models/agentic_sdlc.sidecar.yaml
MANTHAN_OUTPUT_DIR=outputs
MANTHAN_OLLAMA_BASE_URL=http://localhost:11434
MANTHAN_OLLAMA_MODEL=llama3.1
```

Configuration should allow changing:

1. Output directory.
2. Capability model file.
3. Capability model sidecar file.
4. Ollama base URL.
5. Ollama model.

Optional project-local config may also be supported later:

```text
.manthan/config.yaml
```

For V1, `.env` is sufficient. `.manthan/config.yaml` is a possible future convenience, not required for the first version.

## 18. Data Model

Core entities:

1. Domain
2. Capability
3. Question
4. AnswerOption
5. AssessmentSession
6. UserContext
7. CapabilityScore
8. DomainScore
9. OverallResult
10. RoadmapItem
11. CapabilityModel
12. CapabilityModelSidecar

### 18.1 Capability

Fields:

1. id
2. name
3. domain_id
4. description
5. examples
6. primer
7. level_expectations
8. source_references

### 18.2 Capability Model Sidecar

Fields:

1. model_id
2. model_version
3. generated_at
4. generator_model
5. domain_primers
6. capability_helper_text
7. questions
8. scoring_guidance
9. coaching_guidance
10. roadmap_guidance

### 18.3 Question

Fields:

1. id
2. capability_id
3. type
4. prompt
5. help_text
6. options
7. scoring
8. required

### 18.4 Assessment Result

Fields:

1. assessment_id
2. started_at
3. completed_at
4. user_context
5. answers
6. capability_scores
7. domain_scores
8. overall_level
9. confidence
10. generated_roadmap

## 19. Setup Behavior

The app should provide a friendly setup check:

1. Verify Python runtime through uv.
2. Verify required packages are installed by uv.
3. Verify `.env` exists or create it from `.env.example`.
4. Verify the configured capability model file exists.
5. Verify the configured sidecar file exists and is compatible with the configured capability model.
6. Verify output directory can be created.
7. Verify Ollama availability when LLM-enhanced coaching is requested.
8. Verify configured Ollama model availability when Ollama is used.

If Ollama is unavailable and a valid sidecar already exists, the user should be able to continue in deterministic mode. In deterministic mode:

1. Assessment still works.
2. Scores still work.
3. Exports still work.
4. Roadmap uses static guidance from the sidecar file.
5. LLM-enhanced explanations are disabled.

If no valid sidecar exists during normal assessment, the app should stop. It should explain that the capability package is incomplete and that an author must run:

```text
uv run manthan --prepare
```

The normal assessment flow should not attempt to generate the sidecar for the assessee.

## 20. Error Handling

The app should handle:

1. Missing or invalid capability model.
2. Missing or invalid sidecar.
3. Invalid scoring configuration.
4. Interrupted assessments.
5. Ollama service unavailable.
6. Ollama timeout.
7. Output directory write failure.
8. Excel export failure.

Interrupted assessments should be resumable from the last completed answer.

## 21. Testing Strategy

V1 should include tests for:

1. Capability model loading.
2. Schema validation.
3. Sidecar loading.
4. Model and sidecar compatibility validation.
5. Question scoring.
6. Capability score calculation.
7. Domain score calculation.
8. Overall maturity level calculation.
9. CSV export.
10. Excel export.
11. Report generation with deterministic fallback.

Manual TUI testing should verify:

1. Full assessment can be completed.
2. Assessment can be resumed.
3. Normal assessment stops clearly when sidecar is missing.
4. `--prepare` can generate and validate a sidecar.
5. Ollama unavailable path works when a sidecar exists.
6. Exports are created.
7. Radar chart is generated.

## 22. Suggested MVP Scope

The MVP should include:

1. Textual TUI.
2. Structured capability model file.
3. `.env`-based model and Ollama configuration.
4. Author-only `--prepare` flow for sidecar generation and validation.
5. Assessment-time sidecar loading.
6. One coach-led assessment mode.
7. Two scored evidence-based questions per capability.
8. Deterministic scoring with scores hidden until final results.
9. Overall maturity result using the selected model's configured levels.
10. Domain and capability scores on final results.
11. Roadmap grouped by capability level.
12. Local Ollama coaching if available.
13. Static fallback coaching if Ollama is unavailable and a sidecar exists.
14. Markdown report.
15. CSV export.
16. Excel export.
17. Radar chart image.

## 23. Future Enhancements

Potential later versions:

1. Team aggregation command that reads multiple `scores.csv` files.
2. Team radar chart and heatmap.
3. Role-specific target profiles.
4. FDA overlay assessment.
5. Historical progress tracking for an individual.
6. Question calibration based on prior answers.
7. Import/export of capability model versions.
8. HTML report with richer visual styling.
9. Browser-based UI.
10. Optional local SQLite storage.

## 24. Open Questions

These decisions can be made after the first spec draft:

1. Which Ollama model should be the documented default?
2. What should the `--prepare` sidecar review experience look like: accept generated content as-is, show a summary, or require explicit review of every generated question?
3. Should generated reports use the capability model's official name, a Manthan-branded name, or both?
4. Should the final roadmap include only gaps blocking the next level, or also stretch capabilities from higher levels?

## 25. Initial Product Decisions

Based on current direction, the following decisions are accepted for V1:

1. Product name: Manthan.
2. Audience: individual software engineer.
3. Assessment target: person, not team.
4. Tone: professional and reflective.
5. Interface: local TUI using Textual.
6. Runtime: Python managed by uv.
7. LLM: local Ollama.
8. Capability source: local file selected through `.env`; the Agentic SDLC model derived from `Agentic_SDLC_Presentation_v6.html` is the first example model.
9. Scoring: deterministic and evidence-based.
10. Assessment mode: one coach-led assessment flow, approximately 60 minutes, with two scored questions per capability.
11. Teaching: short primer before each domain, deeper teaching after answers.
12. Score reveal: hide numeric scores until final results.
13. Roadmap: grouped by capability level.
14. Results: overall model-defined maturity, radar chart, per-capability scores, learning roadmap, downloadable report.
15. Exports: CSV and Excel suitable for later aggregation.
