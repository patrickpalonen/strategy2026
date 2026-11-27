# Version log

All version updates and changes will be marked in here with a timestamp for time of commit to GitHub, brief description of what was changed or updated along with 'patch notes' and method of execution, review and steps taken.

**Rules** (rule 14 in [CLAUDE.md](../CLAUDE.md)):
- Version codes start at 1.00 and go up by 0.01 per update. Newest first.
- Add the entry **in the same commit** as the change, with timestamp and commit `pending`. A commit can't contain its own hash, so fill both in with the next update.
- Each entry has: **Patch notes** (what changed), **Method** (how it was done), **Review / steps** (how it was checked).
- Revert: `git checkout <commit>` to look at a version, or `git revert <commit>` to undo it on `main`.

---

## 1.01: pending · pending
- **Patch notes:**
  - Added mandatory hackathon development principles to `CLAUDE.md`, checked by every AI session before each task: KISS, MVP first, no infrastructure without clear immediate benefit, preserve existing infrastructure, evidence vs assumptions, and this versioning rule.
  - Turned this version log into Markdown with the fields above.
  - Added `versions/` to the folder tables in `CLAUDE.md` and `README.md`.
- **Method:** Edited `CLAUDE.md` and `README.md`. Merged this file with the version created on GitHub (commits `964f1af`, `706429f`, `71a110f`), which had been saved as RTF: its description sentence is kept above as plain text. Local commit rebased onto `origin/main`. No force push.
- **Review / steps:** Offline tests 34 passed. Fetched remote before pushing and resolved the add/add conflict on this file. The pre-commit secret hook ran.

## 1.00: 2026-11-27 18:40 +0200 · `5069ea2`
- **Patch notes:** Initial shared hackathon workspace.
  - Python 3.15 + Streamlit app with mock mode.
  - OpenRouter LLM client (`core/llm.py`) and Eevo decision-model client (`core/eevo.py`), plus a generic data API client.
  - Secret-blocking pre-commit hook.
  - Workspace folders: `resources/`, `data/`, `workflows/`, `templates/`, `drafts/`, `outputs/`, `prompts/`.
  - README onboarding and CLAUDE.md rules.
- **Method:** Built with Claude Code. LLM and Eevo clients written from the official OpenRouter quickstart and Eevo OpenAPI spec.
- **Review / steps:**
  - Offline tests: 34 passed.
  - Live tests: one tiny OpenRouter request; Eevo key checked on its free endpoint.
  - Secret scan compared all files against the real `.env` values: no matches.
  - `.env`, `.venv/` and caches verified as excluded.
  - Pushed as a fast-forward, no force.
