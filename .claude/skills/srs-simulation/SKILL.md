---
name: srs-simulation
description: Run the five-round Strategic Response Simulation on the six Maritime agents (res -> updater -> gen -> ver -> coach per round, then comp). Use when the user types `agent: "<strategic action>"`, or asks to continue, approve, stop or compare a simulation in simulation_rounds/.
---

# Strategic Response Simulation (six agents, five rounds)

Spec: [agents/README.md](../../../agents/README.md#strategic-response-simulation-six-agents-five-rounds). Python: macOS `.venv/bin/python`, Windows `.venv\Scripts\python`.

## `agent: "<action>"`: start, then run round 1
The command itself is the user's OK to pay for round 1 (at most $2.35, typically about $0.90). Nothing else is.
1. If the action is materially ambiguous (no clear actor, market or move), ask one question. Otherwise go ahead and write down the assumptions you make.
2. `python -m agents.sim start "<action>"` (add `--objective "..."` if the user gave one, and `--surprise` for the scripted tariff-deal event). Show the printed summary and cost estimate.
3. `python -m agents.sim run <sim_id>` **in the background** (up to ~40 minutes). Don't start it twice.

## After each round
- Show the printed round summary (from `round_summary.md`): the action tested, top reactions, world-state changes, cumulative changes, the response, the verdict, open risks, pending consequences and the proposed next action, then ask the exact question it ends with. Use AskUserQuestion or the wrap-up box, with options to approve, modify the action, adjust assumptions, ask for more verification, or stop.
- Commit the round's records to `main` (`simulation_rounds/<sim_id>/` only), with a short entry in `versions/README.md` (rule 14), then `git pull --rebase origin main`, `pytest` and push. Never commit anything from a VM's `/data`.
- **Never start the next round without a clear yes in chat for that round.** Each yes covers one round (≤ $2.35).
  - Yes: `python -m agents.sim approve <sim_id>`, then `run` in the background.
  - Modify: `approve <sim_id> --action "<the user's words>" --note "..."`. The coach's lever shifts are dropped; UPDATER quantifies the new text and VER checks it.
  - Assumptions: `--assume sea_pts_per_eur_m=low` (keys in `data/vireon/srs_config.json` "assumptions").
  - Stop: `python -m agents.sim stop <sim_id>`.
- `PAUSED` (VER failed twice): show the findings and ask whether to `run <sim_id> --accept-failed` (recorded as a decision) or stop.
- `INTERRUPTED`: fix the cause (spending limit, Maritime timeout), then `run` again. Finished stages aren't repeated, and a resent job isn't paid for twice.

## After round 5
Ask: "Do you approve running COMP-AGENT on the full five-round trajectory?" (at most $0.50). On yes: `approve <sim_id>`, then `compare <sim_id>`. Deliverables land in `outputs/<sim_id>/`. Commit them with the records and a version entry.

## Free rehearsal
`start "<action>" --mock` runs everything locally with mock replies: no keys, no cost. Use it for demos of the flow and for testing.
