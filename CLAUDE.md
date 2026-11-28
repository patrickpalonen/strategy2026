# Project instructions (shared by both teammates and their Claude Code sessions)

Aaltoes PROMPT Strategy Hackathon, 28–29 Nov 2026 (https://prompthack.aaltoes.com/hackathon-05). Challenges are revealed at 10:00 Saturday and submissions are due Sunday 15:00. The challenge isn't known yet, so keep everything flexible. Priorities: a working demo and a clear strategic answer first, then polish. Prefer the simplest thing that works.

## MANDATORY: Hackathon development principles
**Every AI/LLM session (Claude Code or otherwise) must check these rules before performing any task, and follow them. They take precedence over the rest of this file.**

We are a two-person team in a two-day strategy hackathon. Our primary objective is to solve a meaningful business problem and demonstrate measurable business value through a functional prototype.

1. Prioritize simplicity over technical sophistication. Follow KISS (Keep It Simple).
2. Build the minimum viable solution before expanding functionality.
3. Do not introduce dependencies, abstractions, services or architectural layers without a clear immediate benefit.
4. Use existing functionality wherever possible.
5. Prefer working end-to-end solutions over perfectly engineered individual components.
6. Use external APIs only when they meaningfully improve the solution.
7. Avoid premature optimization and excessive documentation.
8. Focus testing on critical functionality and demo reliability.
9. Clearly distinguish validated evidence from assumptions.
10. Challenge unnecessary complexity in proposed solutions, including your own.
11. Prioritize business impact, usability, reliability and presentation quality.
12. **Before proposing additional infrastructure**, ask whether it directly contributes to solving the challenge or improving the final demonstration. If it doesn't, don't propose it.
13. **Preserve the existing working infrastructure.** Do not expand or refactor it unnecessarily.
14. **Log every change in `versions/README.md`.** Every change, update, patch or improvement that is committed to Git gets a version log entry. Each entry has:
    - **Version code:** starts at 1.00 and goes up by 0.01 per update (1.00 → 1.01 → 1.02 …).
    - **Commit timestamp:** `YYYY-MM-DD HH:MM +TZ`.
    - **Commit hash:** fill this in once it's known (see below).
    - **Patch notes:** what changed.
    - **Method:** how it was done.
    - **Review / steps:** how it was checked.

    How to do it:
    - Add the entry in the **same commit** as the change.
    - A commit can't contain its own hash, so label the newest version **Current** instead of a timestamp and hash. When adding the next version, replace the previous one's **Current** with its actual commit timestamp and hash.
    - To revert to a version, use `git checkout <commit>` or `git revert <commit>`, taking the hash from that version's entry.
15. **Read the Maritime CLI instructions at https://maritime.sh before running `maritime` commands.** The CLI reference is at https://maritime.sh/docs/cli.md.

## Stack
- **Cross-platform: macOS and Windows.** Patrick uses macOS (Terminal) and Veikka uses Windows (PowerShell).
  - Give setup and run commands for both systems.
  - Don't hardcode OS-specific paths or commands in Python. Use `pathlib` and `encoding="utf-8"`.
  - Keep `.githooks/*` with Unix (LF) line endings, which `.gitattributes` enforces.
- Python 3.15 (tested on 3.15.2; pinned in `.python-version`), Streamlit UI (`app/`), plain Python package for logic (`core/`)
- LLM: OpenRouter (`https://openrouter.ai/api/v1`) through the OpenAI Python SDK, centralized in `core/llm.py`. The key and model come **only** from `.env` (`OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, default `~anthropic/claude-sonnet-latest`). Any call can override `model=`. Never hardcode a model ID in code, and never call an LLM SDK directly outside `core/llm.py`.
- Timeouts, retries and the output token cap are set in `.env` (`LLM_TIMEOUT_SECONDS`, `LLM_MAX_RETRIES`, `LLM_MAX_TOKENS`). LLM failures raise `llm.LLMError`, whose message is safe to show.
- OpenRouter is the **app's** runtime only. Don't change Claude Code's own authentication or model settings.
- Eevo decision model (optional, independent of OpenRouter): `core/eevo.py` covers `classify`, `score`, `probability`, `rank`, `decide` and `stakeholder_summary`. Key: `EEVO_API_KEY`. Mock: `EEVO_USE_MOCK`, which defaults to `USE_MOCK`. Never call Eevo outside `core/eevo.py`.
- **Paid requests need a person's OK.** `eevo.decide()` costs $0.15 per call. LLM and SystemOne calls are cheap but not free. Develop and test with mocks. Run real calls, including `pytest -m live`, only when someone asks for them. `eevo.check_key()` is free.
- `pytest` runs offline. `pytest -m live -s` makes one tiny paid OpenRouter request and a free Eevo key check.
- Note: `.env` is loaded even when shell variables are unset, so `pytest -m live` uses whatever keys are in `.env`.
- External data APIs (Eevo / Upright Project, partner APIs) through `core/data_api.py`, configured per source with `<NAME>_API_BASE_URL` / `<NAME>_API_KEY`
- Run with `streamlit run app/streamlit_app.py`. Test with `pytest`. With `USE_MOCK=1` (the default) everything runs without keys.

## Secrets (non-negotiable)
- Never hardcode API keys, tokens, or URLs that contain credentials. Read them only through `core/config.py`, which loads `.env`.
- Never commit `.env`. Add new variables to `.env.example` with an empty value.
- Never print or log secrets, or put them in issues, PRs, commit messages, or any workspace folder (`drafts/`, `outputs/`, `resources/`, ...).
- The UI must never display a key. Use `config.openrouter_key_is_set()` / `config.eevo_key_is_set()` for status.
- Confidential partner data goes in `data/private/` (gitignored), never anywhere else in the repo.
- The pre-commit hook in `.githooks/` must stay enabled. Do not use `--no-verify` to get around it.

## Repository layout
| Folder | Purpose |
|---|---|
| `app/` | Streamlit UI (code) |
| `core/` | Logic: LLM, data APIs, pipeline, contract (code) |
| `tests/` | pytest |
| `prompts/` | LLM prompt templates the app loads (`core.prompts.load("name")`) |
| `resources/` | Reference material: challenge briefs, rubrics, partner/API docs. Read-only once saved |
| `data/` | Datasets. Small samples are committed; `raw/`, `private/` and `cache/` are gitignored |
| `workflows/` | Step-by-step processes for humans and Claude Code to follow |
| `templates/` | Document skeletons. Copy them and fill in the copy |
| `drafts/` | Work in progress, one file per person per topic: `<initials>-<topic>.md` |
| `outputs/` | Agreed, final deliverables for the submission |
| `versions/` | Version log of every committed change (see rule 14) |
| `agents/` | Six Maritime agents: the self-improving loop (Generator, Verifier, Coach) and the five-round Strategic Response Simulation (+ Responder, Updater, Comparison). See `agents/README.md` |
| `simulation_rounds/` | Write-once records of each simulation, by id and round (see its README) |
| `draft-results/` | The Verifier's verdicts (on branch `agent/verifier`, not `main`) |

Each folder has a README with its own rules.

## How Claude Code sessions should work in this repo
1. **Get context first.** Read the relevant challenge brief and rubric in `resources/` before any analysis. If they're missing, ask for them.
2. **Follow a workflow** from `workflows/` when one fits the task, and start new documents from `templates/`.
3. **Write to `drafts/` by default**, as `<initials>-<topic>.md` using the initials of the person running the session (Patrick = `pp`, Veikka = `vk`). Write to `outputs/` only when explicitly asked.
4. **Don't edit the other teammate's files.** That means their drafts, and code outside your own workstream. Create a new file and link to theirs instead.
5. **Cite sources.** Name the `resources/` and `data/` files, or the API, behind each claim. Say clearly when something is an assumption.
6. **Prompt changes go in `prompts/`, not Python.** Add a variant file rather than overwriting a prompt the demo uses.

## Ownership (to avoid merge conflicts)
| Area | Owner | Files |
|---|---|---|
| Workstream A (Core: data + LLM) | Patrick | `core/` except `contract.py` and `config.py`, `prompts/`, `agents/`, `Dockerfile`, `tests/test_core*.py`, `tests/test_agents.py` |
| Workstream B (UI + demo) | Veikka | `app/`, `.streamlit/config.toml`, `tests/test_ui*.py` |
| Shared, change together | both | `core/contract.py`, `core/config.py`, `requirements.txt`, `.env.example`, `.gitignore`, `README.md`, `CLAUDE.md` |
| Shared workspace | each file's author | `drafts/` (by initials), `resources/`, `data/`, `workflows/`, `templates/` |
| Final deliverables | agreed by both | `outputs/` |

- Only edit code in your own workstream. If you need something from the other side, ask, or add a TODO in your own code.
- `core/contract.py` is the only interface between A and B. The UI imports nothing from `core` except `contract` and `config`.
- `core/mock.py` must always return the same shape as `core/pipeline.py`, so B can work with `USE_MOCK=1` and no keys.
- Change shared files in small dedicated commits and tell your teammate.
- In workspace folders, prefer creating a new file over editing an existing one.

## Git workflow
- Branches: `a/<topic>` for Workstream A and `b/<topic>` for B. Workspace-only changes (drafts, resources) can go straight to `main` in small commits.
- Merge to `main` often (at least every 1–2 hours). Before you push: `git pull --rebase origin main`, then `pytest`.
- `main` must always run. Never force-push `main`.

## Code style
- Keep it short and readable. No new frameworks or abstractions unless they're needed for the demo.
- On failure, the pipeline returns `Result(error=...)` rather than raising, so the demo never shows a stack trace.
