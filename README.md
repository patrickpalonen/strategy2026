# strategy2026

Shared repository for Veikka & Patrick's entry to the [Aaltoes PROMPT Strategy Hackathon](https://prompthack.aaltoes.com/hackathon-05), 28–29 Nov 2026.

**InsightLabs**, our answer to the [Atenos challenge](resources/atenos-brief.md) *"See the response before you move"*: a leadership team enters a strategic move, and six AI agents on Maritime play out five rounds of how the stakeholders that matter, outside and inside the company, respond. The result is a decision-ready brief that compares the outcomes. Case data: the fictional company Vireon (`data/vireon/`).

This repo is two things:
1. **A strategic workspace** (`resources/`, `data/`, `workflows/`, `templates/`, `drafts/`, `outputs/`) where both of us and our Claude Code sessions research, analyse and write up our answer.
2. **The InsightLabs app**: a Streamlit UI (`app/`) on top of the six-agent Strategic Response Simulation (`agents/`, `core/`), with LLM calls through OpenRouter.

## Stack
Python 3.15 · Streamlit (UI) · OpenRouter LLM API through the OpenAI Python SDK · httpx (data APIs) · pytest

> OpenRouter is only the **app's** runtime LLM. Claude Code sessions keep their own login and model.

## Setup (do this once per machine)

This project works on **macOS** and **Windows**, and both use **Python 3.15**. Follow the section for your system: [macOS (Terminal)](#macos-terminal) or [Windows (PowerShell)](#windows-powershell).

### macOS (Terminal)

1. **Install Python 3.15** (the project is developed and tested on 3.15.2; macOS ships 3.9, which is too old):
   ```bash
   brew install python@3.15
   ```
2. **Clone and create a virtual environment:**
   ```bash
   git clone https://github.com/patrickpalonen/strategy2026.git
   cd strategy2026
   python3.15 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Enable the secret-blocking git hook** (required):
   ```bash
   git config core.hooksPath .githooks
   chmod +x .githooks/pre-commit
   ```
4. **Create your local `.env`.** This copies the template only if you don't have a `.env` yet, so it never overwrites your keys:
   ```bash
   [ -f .env ] || cp .env.example .env
   ```
   That's enough for mock mode (`USE_MOCK=1`), which needs no keys. Workstream B can stop here.
5. **For real LLM calls**, open `.env` and set:
   - `OPENROUTER_API_KEY`: create one at https://openrouter.ai/settings/keys. Each of us can use our own key, or share the team key through a password manager or DM.
   - `USE_MOCK=0`

   **`.env` is gitignored. Never commit it, and never paste a key into code, docs, chat logs or Claude Code prompts.**
6. **Optional, for Eevo:** set `EEVO_API_KEY` (from https://eevo.io/keys) and `EEVO_USE_MOCK=0`. See [Eevo decision model](#eevo-decision-model-optional).
7. **Check the connections.** This sends one tiny OpenRouter request (a fraction of a cent) plus a free Eevo key check, and skips whichever key isn't set:
   ```bash
   pytest -m live -s
   # → OpenRouter OK: ~anthropic/claude-sonnet-latest → anthropic/claude-sonnet-…, reply='OK', tokens=…
   # → Eevo OK: key accepted (…)
   ```

### Windows (PowerShell)

These steps do the same as the macOS steps above. Run them in **PowerShell** (not Command Prompt).

1. **Install Git and Python 3.15.** Git for Windows also provides the shell the git hook needs.
   ```powershell
   winget install --id Git.Git -e
   winget install --id Python.Python.3.15 -e
   ```
   If `winget` isn't available, download the installers from https://git-scm.com/download/win and https://www.python.org/downloads/ instead. In the Python installer, tick **"Add python.exe to PATH"**.
   Then close and reopen PowerShell, and check both are installed:
   ```powershell
   git --version
   py -3.15 --version
   ```
2. **Clone and create a virtual environment:**
   ```powershell
   git clone https://github.com/patrickpalonen/strategy2026.git
   cd strategy2026
   py -3.15 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
   If activation fails with *"running scripts is disabled on this system"*, allow local scripts once, then activate again:
   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   .\.venv\Scripts\Activate.ps1
   ```
3. **Enable the secret-blocking git hook** (required). Git for Windows runs the hook with its own shell, so there's no `chmod` step:
   ```powershell
   git config core.hooksPath .githooks
   ```
4. **Create your local `.env`.** This copies the template only if you don't have a `.env` yet, so it never overwrites your keys:
   ```powershell
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   ```
   That's enough for mock mode (`USE_MOCK=1`), which needs no keys. Workstream B can stop here.
5. **For real LLM calls**, open `.env` with `notepad .env` and set `OPENROUTER_API_KEY` and `USE_MOCK=0`, as in macOS step 5. The same rules apply: **never commit `.env` or paste a key anywhere else.**
6. **Optional, for Eevo:** as in macOS step 6.
7. **Check the connections**, as in macOS step 7:
   ```powershell
   pytest -m live -s
   ```

To check that everything works without any keys, run `pytest` and look for all tests passing.

## Run

```bash
source .venv/bin/activate
streamlit run app/streamlit_app.py      # opens http://localhost:8501
```

On Windows (PowerShell):
```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app/streamlit_app.py      # opens http://localhost:8501
```

The sidebar has a **mock mode** toggle (fake answers, no keys needed), a **model** field for switching models without editing `.env`, and shows whether a key is set (never the key itself).

## Configuring the LLM (OpenRouter)
Everything is set in `.env`, with no code changes needed:

| Variable | Default | Meaning |
|---|---|---|
| `OPENROUTER_API_KEY` | (none) | Your OpenRouter key |
| `OPENROUTER_MODEL` | `~anthropic/claude-sonnet-latest` | Any [OpenRouter model](https://openrouter.ai/models) ID or `~…-latest` alias |
| `LLM_TIMEOUT_SECONDS` | `60` | Per-request timeout |
| `LLM_MAX_RETRIES` | `2` | Automatic retries on connection errors, 429 and 5xx |
| `LLM_MAX_TOKENS` | `2000` | Output token cap per request |
| `LLM_TEMPERATURE` | `0.7` | Sampling temperature |

**Switching models:** change `OPENROUTER_MODEL`, e.g. `~anthropic/claude-opus-latest`, `~openai/gpt-sol-latest`, `~google/gemini-pro-latest`, `~google/gemini-flash-latest`, `~x-ai/grok-latest`. `~…-latest` aliases always resolve to the newest model in that family. Pin an exact ID (e.g. `anthropic/claude-sonnet-5.5`) if results must stay reproducible.

From code (`core/llm.py`): `llm.ask(prompt, system=..., model=...)`, `llm.chat(messages)`, `llm.ask_json(prompt)`. Any call can override `model=`, `max_tokens=` and `temperature=`. Failures raise `llm.LLMError` with a short message that never contains the key. The pipeline shows that message in the UI.

## Eevo decision model (optional)
[Eevo](https://eevo.io) (Upright Project) is a decision model. It answers typed questions about a situation with probabilities, and weighs options by their consequences for each stakeholder. It's optional and separate from OpenRouter: the app runs without it. Docs: https://eevo.io/llms.txt.

**Setup:** in `.env`, set `EEVO_API_KEY=eevo_sk_…` (from https://eevo.io/keys) and `EEVO_USE_MOCK=0`. Check the key with `pytest -m live -s`, which uses Eevo's free receipts endpoint and costs nothing.

**Mock mode:** with `EEVO_USE_MOCK=1` (the default, which follows `USE_MOCK`), every Eevo call returns a fake answer in the real format and nothing is sent. You can mock Eevo and the LLM independently.

**Costs:**

| Endpoint | Helpers | Price |
|---|---|---|
| `POST /api/v1/systemone` | `classify`, `score`, `probability`, `rank` | $0.042 per 1M input tokens (fractions of a cent) |
| `POST /api/v1/cb-decision` | `decide` | **$0.15 per decision** |

```python
from core import eevo

# Classification: pick one option (add "unknown" if the text may not say)
eevo.classify(ticket, {"refund": "Refund in full", "partial": "Refund €50", "refuse": "Refuse"},
              "What should the agent do?")
# → {"choice": "refund", "confidence": 0.71, "probabilities": {...}}

# Probability that one statement is true
eevo.probability(ticket, "The customer is attempting fraud.")          # → 0.04

# Score on a scale (levels from lowest to highest)
eevo.score(ticket, "How urgent is it?", ["Not urgent", "Somewhat", "Urgent", "Critical"])

# Ranking: score every item against the query in ONE request, best first
eevo.rank("how do I rotate an API key", {"r1": "…", "r2": "…"})
# → [{"id": "r1", "expected_score": 2.7, ...}, ...]

# Consequence-based decision with stakeholder evaluation ($0.15)
d = eevo.decide(
    context="What is being decided and the facts that separate the options.",
    options=[
        {"id": "A", "description": "Ship now", "consequences": [
            {"id": "a1", "label": "Fix lands early", "description": "About 200 customers …",
             "valence": "benefit", "stakeholders": ["customers"]}]},
        {"id": "B", "description": "Wait 40 minutes", "consequences": [...]},
    ],
    stakeholders=[{"id": "customers", "description": "Affected customers", "values": "Correct invoices"}],
)
eevo.stakeholder_summary(d)   # → [{"stakeholder": "customers", "best": "A", "confidence": 0.99, "ev": {"A": 0.52, "B": -0.45}}]
d["links"]["view_url"]        # Eevo's visual page for the decision
```

For anything the helpers don't cover, `eevo.systemone(state, questions)` and `eevo.decide(...)` take the raw request format from the docs. Write consequences with amounts ("about 200 customers for 40 minutes"), not "customer impact". See Eevo's [writing requests guide](https://eevo.io/api/docs/how-to/writing-requests.md).

**Behaviour:**
- Timeout: 70 s.
- Retries: `429`/`5xx` responses are retried when Eevo asks for a short wait. Long waits, such as the model warming up, fail fast with a "retry in ~N s" message.
- Long decisions: when a decision answers `202`, it's polled for up to 180 s. After that, fetch it later with `eevo.get_decision(id)`.
- Errors: all failures raise `eevo.EevoError` with a short, key-free message.

## Adding another data API
For other partner APIs, add `PARTNER_API_BASE_URL` and `PARTNER_API_KEY` to `.env` (and empty versions to `.env.example`), then call `data_api.get("partner", "/path", params)` or `data_api.post(...)`. Any source name works the same way.

## Test

```bash
pytest              # all offline tests; no keys or network needed
pytest -m live -s   # opt-in: one tiny paid OpenRouter request + free Eevo key check
```

## Project layout

```
app/streamlit_app.py   UI                                     (Workstream B)
core/contract.py       Query/Result types: the A↔B interface  (shared)
core/config.py         reads .env                             (shared)
core/llm.py            OpenRouter LLM client (OpenAI SDK)     (Workstream A)
core/eevo.py           Eevo decision-model client (optional)  (Workstream A)
core/data_api.py       generic client for other partner APIs  (Workstream A)
core/prompts.py        loads prompts/*.md                     (Workstream A)
core/pipeline.py       real runner: data → LLM → Result       (Workstream A)
core/mock.py           fake runner for UI development         (A keeps in sync)
tests/                 pytest

prompts/     LLM prompt templates the app loads
resources/   challenge briefs, rubrics, partner/API docs (read-only once saved)
data/        datasets (raw/, private/, cache/ are gitignored)
workflows/   step-by-step processes for us and Claude Code
templates/   document skeletons; copy, don't edit
drafts/      work in progress: <initials>-<topic>.md (pp-…, vk-…)
outputs/     agreed final deliverables
versions/    version log: every committed change, with version code (1.00, 1.01, …)
```

## Using the workspace
The usual flow is **resources/ + data/ → drafts/ → outputs/**:

1. Save the challenge brief and rubric to `resources/` as soon as they're published.
2. Analyse in `drafts/`, each person in their own `<initials>-<topic>.md` files, following a `workflows/` process and starting from a `templates/` skeleton where one fits.
3. When we agree on something, polish it into `outputs/`.

Claude Code sessions follow the same rules, which are set in [CLAUDE.md](CLAUDE.md): read `resources/` first, write to `drafts/` under your initials, never edit the other person's files, and cite sources. A good first prompt: *"Read resources/ and summarise the challenge and rubric into drafts/pp-challenge-summary.md."*

## Team workflow
See [CLAUDE.md](CLAUDE.md) for file ownership, branching, and secret-handling rules.
