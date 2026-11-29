---
name: srs-simulation
description: Run the five-round Strategic Response Simulation on the six Maritime agents (res -> updater -> gen -> ver -> coach per round, then comp). Use when the user types `agent-run "<strategic action>"` (no gates), `agent-run permissions "<strategic action>"` (approval after every round and before COMP), the older `agent: "<action>"` (same as agent-run permissions), or asks to continue, approve, stop or compare a simulation in simulation_rounds/.
---

# Strategic Response Simulation (six agents, five rounds)

Spec: [agents/README.md](../../../agents/README.md#strategic-response-simulation-six-agents-five-rounds). Python: macOS `.venv/bin/python`, Windows `.venv\Scripts\python`.

| Command the user types | Mode | What it authorises |
|---|---|---|
| `agent-run "<action>"` | **No gates.** Rounds 1-5 and COMP-AGENT run back to back | The whole simulation, up to a $15 spend cap (typical ≈ $5) |
| `agent-run permissions "<action>"` | **Gated.** Stops after every round and before COMP | Round 1 only (≤ $2.35); each later step needs its own yes |
| `agent: "<action>"` | Old name for `agent-run permissions` | Same as above |

In both modes, if the action is materially ambiguous (no clear actor, market or move), ask one question first. Otherwise go ahead and write down the assumptions you make. Add `--objective "..."` if the user gave an objective, and `--surprise` for the scripted tariff-deal event.

## `agent-run "<action>"`: everything, no gates
1. `python -m agents.sim auto "<action>"` **in the background** (about 45-75 minutes). Don't start it twice. Typing the command is the standing approval: every gate is recorded in `decisions.jsonl` with `approved_by: "agent-run (standing approval)"`.
2. It still stops for a person when it must:
   - `AGENT-RUN STOPPED ... PAUSED`: the verifier failed a round after its one correction. Show the findings and ask whether to accept (`python -m agents.sim run <sim_id> --accept-failed`) or stop. After that, `python -m agents.sim auto <sim_id>` resumes the run.
   - `AGENT-RUN STOPPED ... INTERRUPTED`: fix the cause (spending limit, Maritime timeout), then `auto <sim_id>`. Finished stages aren't repeated.
   - `reached the $15.00 cap`: ask before resuming with `auto <sim_id> --max-cost <higher>`.
3. On `AGENT-RUN DONE`: summarise the five rounds (from each `round_summary.md`) and the executive summary. Check COMP's headline figures against `round_05/final_world_state.json` and `outputs/<sim_id>/quantitative_results.json`. Don't commit the records to `main`: the run shares them on the `srs-records` branch automatically (see "Sharing runs").

## `agent-run permissions "<action>"` (or `agent: "<action>"`): gated
The command is the OK to pay for round 1 (at most $2.35, typically about $0.90). Nothing else is.
1. `python -m agents.sim start "<action>"`; show the summary and cost estimate.
2. `python -m agents.sim run <sim_id>` **in the background** (up to about 40 minutes).

### After each round
- Show the printed round summary: the action tested, top reactions, world-state changes, cumulative changes, the response, the verdict, open risks, pending consequences and the proposed next action. Then ask the exact question it ends with. Use AskUserQuestion or the wrap-up box, with options to approve, modify the action, adjust assumptions, ask for more verification, or stop.
- The round's records are shared on `srs-records` automatically when the round ends and after each approval; don't commit them to `main`. Never commit anything from a VM's `/data`.
- **Never start the next round without a clear yes in chat for that round.** Each yes covers one round (≤ $2.35).
  - Yes: `python -m agents.sim approve <sim_id>`, then `run` in the background.
  - Modify: `approve <sim_id> --action "<the user's words>" --note "..."`. The coach's lever shifts are dropped; UPDATER quantifies the new text and VER checks it.
  - Assumptions: `--assume sea_pts_per_eur_m=low` (keys in `data/vireon/srs_config.json` "assumptions").
  - Stop: `python -m agents.sim stop <sim_id>`.
- `PAUSED`: show the findings and ask whether to `run <sim_id> --accept-failed` (recorded as a decision) or stop.
- `INTERRUPTED`: fix the cause, then `run` again. Finished stages aren't repeated, and a resent job isn't paid for twice.
- To switch a gated simulation to no gates mid-way, the user can say so; then run `python -m agents.sim auto <sim_id>`.

### After round 5
Ask: "Do you approve running COMP-AGENT on the full five-round trajectory?" (at most $0.50). On yes: `approve <sim_id>`, then `compare <sim_id>`. Deliverables land in `outputs/<sim_id>/` and are shared on `srs-records` automatically.

## "already running in another process"
Another run (often the UI) is working on that simulation. Don't start a second one. Wait for it, and check `python -m agents.sim status <sim_id>` (`running_in`). Only if that process is gone and the lock wasn't cleared automatically: `python -m agents.sim unlock <sim_id>`.

## Sharing runs
Every real run (not `-mock`) pushes `simulation_rounds/<sim_id>/` and `outputs/<sim_id>/` to the GitHub branch `srs-records` when it releases its run lock (round done, stopped, interrupted, COMP done) and after `approve`/`stop`. Each UI pulls everyone's runs from that branch at most once a minute, so they show in Recent insights. If a run says "Not shared yet" (offline), share it later with `python -m agents.records publish <sim_id>`. `python -m agents.records sync` pulls by hand.

## Free rehearsal
Add `--mock` to `start` or `auto` to run everything locally with mock replies: no keys, no cost.
