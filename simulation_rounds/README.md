# simulation_rounds/: the record of every Strategic Response Simulation

Written by `python -m agents.sim` (see [agents/README.md](../agents/README.md#strategic-response-simulation-six-agents-five-rounds)). One folder per simulation; files are **write-once**. Human decisions are appended, never edited in.

```
<simulation_id>/
  simulation_config.json     action, objective, constraints, assumptions, mode, agents/VMs, source-data version
  initial_world_state.json   W(1): engine parameters (low/base/high), metrics, empty pending list and ledger
  manifest.json              status, current round, verdicts, cost so far, the proposed next action
  decisions.jsonl            human approvals, modifications, assumption changes, stops (one event per line)
  final_comparison.json      COMP-AGENT output (after round 5 and an approval)
  round_0N/
    action.json, strategic_action.md   A(r): the action tested and where it came from
    initial_world_state.json           W(r): the accepted world from round r-1 (never a reset)
    stakeholder_responses.json         RES output (+ model, effort, cost)
    world_state_update.json            UPDATER output + the Python transition (applied / deferred / rejected) + provisional W(r+1)
    company_response.json              GEN output
    verification_report.json           VER verdict and findings (*.attemptN.json = before a correction)
    coach_assessment.json              COACH assessment and the refined response
    final_world_state.json             W(r+1), accepted
    round_summary.md                   the leadership summary shown at the approval gate
```

Final deliverables go to `outputs/<simulation_id>/`. Mock runs (ids ending `-mock`) are for rehearsal; commit them only if they're useful.
