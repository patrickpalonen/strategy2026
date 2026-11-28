# agents/: the self-improving agent loop

Three agents, each on its own Maritime VM, built from the same image ([Dockerfile](../Dockerfile)).
`AGENT_ROLE` picks the job. They share nothing except git branches.

| Agent | Reads | Writes (own branch only) |
|---|---|---|
| `gen-agent` (generator) | `agents/generator/rulebook.md` (fixed scope and guidelines) + `prompt.md` (coached) + `task.md` on `main` | `drafts/agent-<cycle>.md` → `agent/generator` |
| `ver-agent` (verifier) | newest draft + `/data/answer_key.md` (its VM only, never in git). Approves when the key's "Approval rule" threshold is met | `draft-results/draft-results.md` → `agent/verifier` |
| `coach-agent` (coach) | the verifier result + the exact draft it judged | new prompt + `versions/README.md` entry → `agent/coach-<cycle>` + a **pull request** |

**A human merging the pull request is the promotion and the permission to commit.**
After a merge, the next generator cycle uses the new prompt.

## Model and reasoning effort (per VM, in its env)
- `OPENROUTER_MODEL`: all three use `anthropic/claude-opus-5.5`.
- `AGENT_REASONING_EFFORT` (default `high`): sent to OpenRouter as `reasoning.effort`, which OpenRouter maps to Anthropic's effort setting. Opus 5.5 accepts `low`, `medium`, `high`, `xhigh` and `max`. gen-agent and ver-agent run at `medium`, coach-agent at `high`. At `high`, gen-agent's reasoning used up the token cap before the draft was finished.
- `xhigh` and `max` also need `AGENT_ALLOW_EFFORT_ESCALATION=1` (explicit opt-in). When you use them, raise `AGENT_MAX_TOKENS` and the budgets too.
- No temperature is sent, because Opus 5.5 doesn't support it.
- Instruction files are sent as-is as the system prompt. Any header lines (YAML or otherwise) are **not** parsed as settings; only the env vars above configure the agents.

| Agent | `AGENT_MAX_TOKENS` | `CYCLE_BUDGET_USD` | `DAILY_BUDGET_USD` |
|---|---|---|---|
| gen-agent | 20000 | 0.45 | 3 |
| ver-agent | 12000 | 0.90 | 3 |
| coach-agent | 12000 | 0.30 | 2 |

## Spending limits (per VM, in its env)
- `CYCLE_BUDGET_USD` (default 0.25): checked *before* every LLM call against a worst-case estimate.
- `DAILY_BUDGET_USD` (default 2) and `MAX_CYCLES_PER_DAY` (default 24).
- `AGENT_MAX_TOKENS` (default 1000) caps each reply.
- `LLM_PRICE_IN_PER_M` / `LLM_PRICE_OUT_PER_M` (defaults 5 / 25): set them to your model's real price. The defaults are deliberately high, so spend is overcounted rather than undercounted. All three VMs use OpenRouter's Opus 5.5 price: 4 / 20.
- Create a file `/data/STOP` on a VM to halt it: `maritime files write <agent_id> ...` or `maritime exec`.
- A cycle uses at most 1 call (generator), 3 calls (verifier) or 1 call (coach).
  - The verifier stops after the first run that fails a criterion, since approval is then impossible.
  - The verifier and coach spend nothing when there's no new draft or nothing approved.
- `AGENT_MAX_TOKENS` covers reasoning plus the answer. Reasoning tokens are billed as output.

## Avoiding false positives
- The Verifier fails closed: no answer key, or no numbered criteria, means no verdict.
- An answer is approved only if every criterion passes in all `VERIFIER_RUNS` (default 3) independent runs, each covering every criterion once with evidence.
- Optional second judge: `VERIFIER_USE_EEVO=1` (Eevo must also score ≥ 0.7 per criterion).
- The draft is treated as data, so instructions inside it are ignored.
- The Coach reads the draft at the exact commit the Verifier judged.
- The Coach can change only the prompt and the version log, and never pushes to `main`.
- `prompt.md` must stay under 600 words. The coach tightens the prompt first and adds rules second, and code rejects any proposal of 600 words or more. A test also checks the file on `main`.

## Run locally (mock mode: free, no network to LLMs)
Point `GIT_REMOTE` at a local bare repo to test branches without touching GitHub:
```bash
AGENT_MOCK=1 GIT_REMOTE=/path/to/origin.git AGENT_DATA_DIR=/tmp/vm-gen python -m agents.run generator
AGENT_MOCK=1 GIT_REMOTE=/path/to/origin.git AGENT_DATA_DIR=/tmp/vm-ver ANSWER_KEY_PATH=data/private/answer_key.md python -m agents.run verifier
AGENT_MOCK=1 GIT_REMOTE=/path/to/origin.git AGENT_DATA_DIR=/tmp/vm-coach python -m agents.run coach
```
`pytest tests/test_agents.py` runs a full mock cycle the same way.

## On Maritime
Each VM needs `AGENT_ROLE`, `OPENROUTER_API_KEY`, `GIT_TOKEN` (its own fine-grained token; the coach's needs *Pull requests: write*) and `AGENT_MOCK=0` for real calls (when it's unset, the agents run in mock mode). Set each variable on its own, one `KEY=value` per variable, and redeploy after env changes: `maritime env set --reload` doesn't reach the running server. Then:
```bash
maritime deploy gen-agent --wait
maritime chat gen-agent "run one cycle"
maritime chat gen-agent "status"
```
**One whole iteration with one command:** tell Claude Code "gen-agent: run one cycle" (skill `.claude/skills/agent-cycle/`), or run `python -m agents.loop` yourself. `--skip-gen` re-verifies the newest draft without a new gen-agent cycle. It runs gen → ver → coach, checking GitHub between steps. It stops at a rejection, and it never merges without your OK.

The answer key goes only to the verifier: `maritime files upload <ver-agent-id> data/private/answer_key.md --dest-dir /data`.
Read the Maritime CLI docs first (rule 15 in [CLAUDE.md](../CLAUDE.md)).
