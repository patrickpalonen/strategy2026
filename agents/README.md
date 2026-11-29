# agents/: the agents on Maritime

Six agents, each on its own Maritime VM. Three run the self-improving prompt loop below and also take part in the [Strategic Response Simulation](#strategic-response-simulation-six-agents-five-rounds); three (res, updater, comp) run only the simulation. All are built from the same image ([Dockerfile](../Dockerfile)).
`AGENT_ROLE` picks the job. They share nothing except git branches.

| Agent | Reads | Writes (own branch only) |
|---|---|---|
| `gen-agent` (generator) | `agents/generator/rulebook.md` (fixed scope and guidelines) + `prompt.md` (coached) + `task.md` on `main` | `drafts/agent-<cycle>.md` → `agent/generator` |
| `ver-agent` (verifier) | newest draft + `/data/answer_key.md` (its VM only, never in git). Approves when the key's "Approval rule" threshold is met | `draft-results/draft-results.md` → `agent/verifier` |
| `coach-agent` (coach) | the verifier result + the exact draft it judged | new prompt + `versions/README.md` entry → `agent/coach-<cycle>` + a **pull request** |

**A human merging the pull request is the promotion and the permission to commit.**
After a merge, the next generator cycle uses the new prompt.

## Model and reasoning effort (per VM, in its env)
- `OPENROUTER_MODEL`: all six use `anthropic/claude-opus-5.5`.
- `AGENT_REASONING_EFFORT` (default `high`): sent to OpenRouter as `reasoning.effort`, which OpenRouter maps to Anthropic's effort setting. Opus 5.5 accepts `low`, `medium`, `high`, `xhigh` and `max`. gen-agent, ver-agent, res-agent, updater-agent and comp-agent run at `medium`, coach-agent at `high`. At `high`, gen-agent's reasoning used up the token cap before the draft was finished.
- `xhigh` and `max` also need `AGENT_ALLOW_EFFORT_ESCALATION=1` (explicit opt-in). When you use them, raise `AGENT_MAX_TOKENS` and the budgets too.
- No temperature is sent, because Opus 5.5 doesn't support it.
- Instruction files are sent as-is as the system prompt. Any header lines (YAML or otherwise) are **not** parsed as settings; only the env vars above configure the agents.

| Agent | `AGENT_MAX_TOKENS` | `CYCLE_BUDGET_USD` | `DAILY_BUDGET_USD` |
|---|---|---|---|
| gen-agent | 20000 | 0.45 | 8 |
| ver-agent | 12000 | 0.90 | 8 |
| coach-agent | 12000 | 0.30 | 8 |
| res-agent | 10000 | 0.35 | 5 |
| updater-agent | 10000 | 0.35 | 5 |
| comp-agent | 15000 | 0.50 | 5 |

## Spending limits (per VM, in its env)
- `CYCLE_BUDGET_USD` (default 0.25): checked *before* every LLM call against a worst-case estimate.
- `DAILY_BUDGET_USD` (default 2) and `MAX_CYCLES_PER_DAY` (default 24; set to **60** on all six VMs, because every simulation stage job counts as one cycle and a full run takes 5-7 each from gen-agent and ver-agent). The counters reset at 00:00 UTC.
- `AGENT_MAX_TOKENS` (default 1000) caps each reply.
- `LLM_PRICE_IN_PER_M` / `LLM_PRICE_OUT_PER_M` (defaults 5 / 25): set them to your model's real price. The defaults are deliberately high, so spend is overcounted rather than undercounted. All three VMs use OpenRouter's Opus 5.5 price: 4 / 20.
- Create a file `/data/STOP` on a VM to halt it: `maritime files write <agent_id> ...` or `maritime exec`.
- A cycle uses at most 1 call (generator), 3 calls (verifier) or 1 call (coach).
  - The verifier stops after the first run that fails a criterion, since approval is then impossible.
  - The verifier and coach spend nothing when there's no new draft or nothing approved.
- `AGENT_MAX_TOKENS` covers reasoning plus the answer. Reasoning tokens are billed as output.

## General rule: compact the input instead of stopping
If a call's input would break a cost limit, the agent compacts the input step by step and makes the call as soon as
it fits (`fit_prompt` in [common.py](common.py), used by every agent's LLM call). It never lowers the output token cap
and never raises a limit; the limits stay exactly as set.
1. Whitespace compaction: indentation, trailing spaces and blank lines (lossless; JSON stays valid).
2. Simulation stages only ([srs.py](srs.py) `compact_levels`, also applied by the orchestrator before upload):
   older history to pivotal fields → all history to pivotal fields → world values only (labels and event log go;
   changes are in the transition) → secondary case sections (recent events, instrument readings, spearhead proposal)
   → free text over 400, then 200 characters shortened.
3. Never cut: the action, objective, constraints, ids, numbers, parameters, metrics, pending consequences,
   decisions and the verifier's open conditions.
4. Only if even the most compact input won't fit does the call stop (BudgetExceeded, nothing spent). The steps
   used are recorded in each stage's `meta.input_compaction`.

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

## Strategic Response Simulation (six agents, five rounds)
"See the response before you move": one strategic action played forward over five rounds, each building on the
last. Start it in Claude Code (skill `.claude/skills/srs-simulation/`) with one of two commands:

| Command | Mode |
|---|---|
| `agent-run "<strategic action>"` | **No gates:** rounds 1-5 and COMP-AGENT run back to back, with one standing approval. Each gate is still recorded in `decisions.jsonl` (`approved_by: "agent-run (standing approval)"`). It stops for a person only on a verifier FAIL after its correction, an interruption, or the $15 whole-simulation spend cap. |
| `agent-run permissions "<strategic action>"` | **Gated:** it stops after every round for approval (approve, modify the action, adjust assumptions, more verification or stop) and asks again before COMP-AGENT. `agent: "<action>"` still works as the old name. |

From the shell:
```bash
python -m agents.sim auto "Vireon introduces a 12% surcharge on US separator orders."   # = agent-run
python -m agents.sim auto <sim_id>                                                       # resume an agent-run
```
Gated, step by step (= agent-run permissions):
```bash
python -m agents.sim start "Vireon introduces a 12% surcharge on US separator orders in response to increased import tariffs."
python -m agents.sim run <sim_id>        # one round; then it stops and asks for approval
python -m agents.sim approve <sim_id>    # [--action "..."] [--assume key=low|base|high] [--note "..."]
python -m agents.sim compare <sim_id>    # after round 5 and an approval
```
Add `--mock` to `start` for a free local run (no keys, no Maritime).

| Stage | VM (`AGENT_ROLE`) | Job |
|---|---|---|
| 1 RES | res-agent (`responder`) | How the stakeholders that matter respond to the current action in the current world |
| 2 UPDATER | updater-agent (`updater`) | Turns reactions into proposed, traceable parameter changes (now or delayed) |
| — | orchestrator (Python) | Validates, caps and applies them once; recomputes every metric with `core/engine.py` |
| 3 GEN | gen-agent (`generator`) | The company's counter-response to the updated world (coached `prompt.md` still applies) |
| 4 VER | ver-agent (`verifier`) | Verifies the whole round: PASS / PASS WITH CONDITIONS / FAIL (existing rules + answer key, cited by number) |
| 5 COACH | coach-agent (`coach`) | Leadership view; refines the response that, once a human approves it, becomes the next round's action |
| 6 COMP | comp-agent (`comparison`) | After round 5 and an approval: independent analysis of the whole trajectory → `outputs/<sim_id>/`: executive summary, recommendations, round comparison, action plan, contingencies and risks, **opportunities** (evaluated like the risks: evidence, value, what it takes, what could stop it, trigger to act), monitoring signals, quantitative results |

**Method.** `W(r+1) = T(W(r), A(r), R(r))` and `A(r+1) = HumanApproval(Coach(Verify(Gen(W(r+1)))))`.
- **One authoritative state.** Only the orchestrator ([agents/sim.py](sim.py)) accepts and saves the world ([core/srs_world.py](../core/srs_world.py)). Agents return proposals as JSON. A shift is rejected (and recorded) when it targets a parameter its actor doesn't control, repeats a (source, parameter) pair, reuses an applied id, or carries the action's effect a second time. Shifts are capped at each parameter's `max_shift`.
- **Numbers.** Euro and capacity figures come only from the deterministic engine on `data/vireon/srs_config.json`. Agents tag claims FACT / CALC / ASSUMPTION / SIMULATED.
- **Causal and temporal continuity.** Every change has an id and a source (`ACT-r`, a reaction `Rr-n`, `EVT-r`). Delayed changes wait in `pending` until their round and then apply once; those past round 5 are reported as beyond the horizon. The coach's proposal is never realised in its own round: its lever shifts apply in the next round's transition, after approval.
- **Bounded correction.** On FAIL, the earliest failing stage and everything downstream are redone once with VER's findings, then re-verified. A second FAIL pauses the simulation for a human (`run --accept-failed` or `stop`).
- **Gates.** No round starts without an approval event for the previous one; COMP needs five accepted rounds plus an approval. Completed rounds and deliverables are never overwritten.
- **One run at a time.** Each `run`, `compare` and `auto` holds a lock on its simulation (`data/cache/srs-locks/<sim_id>.lock`, gitignored) and always releases it when it ends, so a clean run never notices it. A second run of the same simulation (for example the UI and a terminal at once) is refused before it sends anything. A lock left by a crashed or killed run is cleared automatically once its process is gone (or after 12 hours); `python -m agents.sim unlock <sim_id>` clears it by hand. `status` shows `running_in`.
- **Checkpoints.** Each stage output is saved on arrival; `run` resumes at the first missing stage. Job ids are deterministic, so a VM never re-runs (or re-bills) a job it has already finished.

**Communication.** The orchestrator uploads `<job_id>.json` to `/data/srs/jobs` on the stage's VM (`maritime files upload`), sends `srs <job_id>` (`maritime chat`), polls `srs-status <job_id>` (free), and downloads `/data/srs/out/<job_id>.json`. Jobs are self-contained, so the VM needs no case data and no git access. GitHub holds the record, not the messages: each real run publishes `simulation_rounds/<id>/` and `outputs/<id>/` to the branch **`srs-records`** ([records.py](records.py)) when it releases its run lock and after `approve`/`stop`. It builds the commit in a temporary index (nobody's checkout, branch or staging is touched), runs the pre-commit secret check, and retries if someone else pushed first. Every UI runs `python -m agents.records sync` at most once a minute, which adds teammates' runs (and moves their manifest and decision log forward, never back, and never over a run that's live here). Mock runs stay local; a failed publish never affects the run and is retried with its next update.

**Cost.** Per round: typically about $0.90, at most $2.35 (the five cycle caps), plus at most one correction. COMP costs at most $0.50. A five-round simulation is typically about $5, at most about $12. VMs: about $1 a month per 2 GB box, awake or asleep (maritime.sh pricing); they auto-sleep after 15 minutes idle.
