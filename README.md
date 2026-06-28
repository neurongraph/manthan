# Manthan

A local, terminal-based self-assessment and coaching platform for individual practitioners. Load a capability model, take an evidence-based assessment, and leave with a scored capability profile and a concrete learning roadmap — all without sending data anywhere.

The capability model file determines the content: the domains, the capabilities, the levels, the questions, and the coaching. Manthan is the framework that runs it.

---

## How it works

Manthan is driven by two files:

| File | Purpose |
|---|---|
| `capability_model.yaml` | Defines the domains, capabilities, levels, and expectation labels |
| `capability_model.sidecar.yaml` | Generated file containing primers, questions, scoring, and coaching |

Any YAML file that conforms to the capability model schema can be loaded. Point `MANTHAN_CAPABILITY_MODEL` at it and run.

### The assessment experience

For each domain you read a short primer, then answer two evidence-based questions per capability — about your actual practices and artifacts, not self-ratings. The full assessment takes roughly 60 minutes for a typical model.

Scores stay hidden until the end. You finish with:

- Your overall maturity level (as defined by the model) with a confidence indicator
- Per-domain and per-capability scores
- A radar chart of your profile
- Strengths, gaps, and a prioritised learning roadmap
- Downloadable report (Markdown), CSV, and Excel exports

Scoring is fully deterministic. Ollama (running locally) provides domain explanations and personalised coaching, but it has no influence over your score.

---

## The Agentic SDLC Capability Model

The first bundled capability model covers AI engineering maturity across five domains:

| Domain | Primary concern |
|---|---|
| AI Usage | How do I interact effectively with AI? |
| Agent Engineering | How do I build an AI worker? |
| Workflow Automation | How do I coordinate AI workers to deliver a software outcome? |
| AI Systems Architecture | How do I design context, knowledge, memory, and retrieval systems? |
| Agentic SDLC | How do I work in an AI-native engineering delivery model? |

It defines five maturity levels (L1–L5) and 22 capabilities. Its sidecar ships with the repository so you can start assessing immediately.

---

## Prerequisites

| Requirement | Notes |
|---|---|
| [uv](https://docs.astral.sh/uv/) | The only thing you need to install manually |
| [Ollama](https://ollama.com/) | For domain primers and coaching. Optional — the assessment works without it using static sidecar content |

---

## Installation

```bash
git clone https://github.com/neurongraph/manthan.git
cd manthan
cp .env.example .env
uv sync
```

If you want Ollama-enhanced coaching, pull a model:

```bash
ollama pull qwen3.6:35b-mlx   # default in .env.example
# or: ollama pull llama3.1
```

Update `MANTHAN_OLLAMA_MODEL` in `.env` to match whichever model you pulled.

---

## Running the assessment

```bash
uv run manthan
```

The terminal interface opens. From the welcome screen you can:

- **Start a new assessment** — begins the full coached flow
- **Resume an incomplete assessment** — pick up from where you left off
- **View previous reports** — browse past results
- **Export prior results** — re-export to CSV, Excel, or Markdown
- **Settings** — change the Ollama model or output directory

### What to expect

1. **Setup check** — verifies the capability model, sidecar, and Ollama availability
2. **Your context** — name/alias, role, years of experience, engineering context (all optional except an ID)
3. **Domain primer** — a brief explanation of the domain before questions begin
4. **Two questions per capability** — evidence-based: what you've built, what practices you follow, how you'd handle a scenario
5. **Domain reflection** — qualitative summary of strengths and gaps after each domain; scores stay hidden
6. **Final results** — overall level, radar chart, per-capability breakdown, and your learning roadmap
7. **Export** — save report and data files to `outputs/`

### Outputs

Each completed assessment writes to its own folder:

```
outputs/assessments/2026-06-28_1430_yourname/
  assessment.json     # full structured result
  answers.csv         # one row per answer, suitable for aggregation
  scores.csv          # one row per capability, suitable for team rollups
  scores.xlsx         # multi-sheet Excel workbook
  report.md           # narrative report
  radar_chart.png     # spider chart across domains
```

---

## Configuration

All settings live in `.env`. The minimal setup is just the model path — everything else has sensible defaults.

```dotenv
# Required: path to your capability model
MANTHAN_CAPABILITY_MODEL=models/agentic_sdlc.yaml

# Sidecar path is auto-derived from the model path (same directory, .sidecar.yaml suffix)
# Override only if you need a non-standard location:
# MANTHAN_MODEL_SIDECAR=models/agentic_sdlc.sidecar.yaml

MANTHAN_OUTPUT_DIR=outputs
MANTHAN_OLLAMA_BASE_URL=http://localhost:11434
MANTHAN_OLLAMA_MODEL=qwen3.6:35b-mlx
```

If Ollama is not running, Manthan falls back to static coaching content from the sidecar. The assessment and all exports still work.

### Using a different capability model

Drop a compatible YAML file into `models/` (or anywhere on the filesystem), update `MANTHAN_CAPABILITY_MODEL` in `.env`, and run prepare mode to generate its sidecar. The assessment, scoring, radar chart, and all exports adapt automatically — there is no Agentic SDLC-specific logic in the framework.

---

## Prepare mode (capability model authors)

Assessment questions, domain primers, coaching notes, and roadmap guidance live in a sidecar file. The Agentic SDLC sidecar ships with the repository, so assessees don't need to run prepare mode.

Prepare mode is for authors who want to generate a sidecar for a new capability model, or regenerate an existing one after edits.

### Running prepare

```bash
uv run manthan --prepare
```

To force full regeneration (ignore the existing checkpoint):

```bash
uv run manthan --prepare --force
```

Prepare saves progress after every capability — you can interrupt and resume without losing work.

### What it generates

For each capability in the model, prepare asks Ollama to write:

- A domain primer (`what_it_means`, `why_it_matters`, examples, deeper explanation)
- Capability helper text and four-band coaching notes (low / emerging / competent / strong)
- Roadmap guidance
- Two evidence-based assessment questions with scored answer options

All output is written to the sidecar file (auto-derived from the model path, e.g. `models/mycapsule.sidecar.yaml`). The assessment reads this file deterministically at runtime.

### Optional web research

Prepare can fetch current sources from the web to enrich primers, questions, and coaching. Enable it in `.env`:

```dotenv
MANTHAN_RESEARCH_ENABLED=true
MANTHAN_RESEARCH_PROVIDER=tavily
MANTHAN_RESEARCH_API_KEY=your_tavily_key
MANTHAN_RESEARCH_MAX_SOURCES=5
```

When enabled, each domain and capability triggers a targeted search. Snippets are injected into Ollama prompts as grounding context and source URLs are stored in the sidecar as citations.

### Verbose logging

Every prepare run writes a detailed log to `logs/prepare-YYYYMMDD-HHMMSS.log`, capturing the exact search query sent to Tavily, the full Tavily response, and the exact prompt and raw response for each Ollama call. The log path is printed at the end of each run.

### Reviewing and editing the sidecar

The sidecar is plain YAML — open it and edit any section directly. The assessment uses the file as-is. Re-run prepare only if you want to regenerate content from scratch.

---

## Authoring a capability model

A capability model YAML needs these top-level keys:

```yaml
model_id: my_model
name: "My Capability Model"
version: "1.0"

levels:
  L1:
    name: "Foundations"
    description: "..."
    order: 1
  # ...

level_order: [L1, L2, ...]

expectation_labels:
  core:
    threshold: 70
    description: "Primary skill expected at this level"
  emerging:
    threshold: 45
    description: "Supporting knowledge expected at this level"
  strong:
    threshold: 85
    description: "Highly proficient; could mentor others"
  not_expected:
    threshold: 0
    description: "Not required at this level"

domains:
  - id: my_domain
    name: "My Domain"
    description: "..."
    primary_concern: "What question does this domain answer?"
    capabilities:
      - my_capability_id

capabilities:
  - id: my_capability_id
    name: "My Capability"
    domain_id: my_domain
    description: "..."
    examples:
      - "Concrete example of this capability in practice"
    level_expectations:
      L1: core
      L2: emerging
```

Once the YAML is ready, point `MANTHAN_CAPABILITY_MODEL` at it and run `uv run manthan --prepare` to generate the sidecar.
