"""Offline tests for the five-round SRS orchestrator (agents/sim.py) and its world state (core/srs_world.py).
No network, no keys: every stage runs in-process with mock replies."""
import json

import pytest

from agents import server, sim, srs
from core import srs_world as sw

ACTION = "Vireon introduces a 12% surcharge on US separator orders in response to increased import tariffs."


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(sim, "SIM_DIR", tmp_path / "simulation_rounds")
    monkeypatch.setattr(sim, "OUT_DIR", tmp_path / "outputs")
    return tmp_path


class Counting(sim.LocalMock):
    """Local mock transport that counts calls, and can fail or alter a stage's reply."""

    def __init__(self, fail_at=None, alter=None):
        super().__init__()
        self.calls, self.fail_at, self.alter = [], fail_at, alter

    def run(self, stage, job):
        self.calls.append((job["round"], stage))
        if self.fail_at == (job["round"], stage):
            raise sim.SimError("simulated outage")
        res = super().run(stage, job)
        if self.alter:
            self.alter(stage, job, res["output"])
        return res


def new_sim():
    sim.start(ACTION, mock=True)
    return sorted(p.name for p in sim.SIM_DIR.iterdir())[-1]


def full_run(sid, t=None):
    for n in range(1, 6):
        assert "complete" in sim.run_round(sid, transport=t)
        sim.approve(sid)


def final(sid, n):
    return sim.read(sim.rdir(sid, n) / "final_world_state.json")


def test_full_simulation_and_feedback_loop(env):
    sid = new_sim()
    full_run(sid)
    assert "Deliverables" in sim.compare(sid)
    # Each round starts from the previous round's accepted world, and tests the approved coach response.
    for n in range(2, 6):
        start, prev = sim.read(sim.rdir(sid, n) / "initial_world_state.json"), final(sid, n - 1)
        assert start["params"] == prev["params"] and start["ledger"] == prev["ledger"] and start["round"] == n
        coach = sim.read(sim.rdir(sid, n - 1) / "coach_assessment.json")["output"]
        assert sim.read(sim.rdir(sid, n) / "action.json")["text"] == coach["refined_response"]["action"]
    # Every change applied exactly once over the whole trajectory.
    ledger = final(sid, 5)["ledger"]
    assert len(ledger) == len(set(ledger))
    # Per-round changes reconcile with initial -> final.
    q = json.loads((sim.OUT_DIR / sid / "quantitative_results.json").read_text(encoding="utf-8"))
    assert all(m["reconciles"] for m in q["metrics"])
    assert {p.name for p in (sim.OUT_DIR / sid).iterdir()} >= {
        "executive_summary.md", "strategic_recommendations.md", "simulation_comparison.md", "action_plan.md",
        "contingencies_and_risks.md", "opportunities.md", "monitoring_signals.md", "quantitative_results.json"}


def test_pending_consequences_survive_and_apply_once(env):
    sid = new_sim()
    sim.run_round(sid)
    pend = final(sid, 1)["pending"]
    assert pend and pend[0]["effective_round"] == 2  # Tallgrass's move lands next round
    sim.approve(sid)
    sim.run_round(sid)
    upd = sim.read(sim.rdir(sid, 2) / "world_state_update.json")["transition"]
    assert [x["id"] for x in upd["applied"] if x.get("matured")] == [pend[0]["id"]]
    assert pend[0]["id"] not in [p["id"] for p in final(sid, 2)["pending"]]


def test_proposed_response_is_not_realised_until_next_round(env):
    sid = new_sim()
    sim.run_round(sid)
    w1 = final(sid, 1)
    coach = sim.read(sim.rdir(sid, 1) / "coach_assessment.json")["output"]
    assert coach["refined_response"]["param_shifts"]["sep_surcharge_pct"] != [0, 0, 0]
    assert w1["params"]["base"]["sep_surcharge_pct"] == 12  # the round-1 action only, not the coach's proposal
    sim.approve(sid)
    sim.run_round(sid)
    assert final(sid, 2)["params"]["base"]["sep_surcharge_pct"] == 9  # applied once, in round 2


def test_earlier_change_alters_later_trajectory(env):
    base_sid = new_sim()
    sim.run_round(base_sid), sim.approve(base_sid), sim.run_round(base_sid)

    def milder(stage, job, out):  # round 1: the action is a 4% surcharge instead of 12%
        if stage == "updater" and job["round"] == 1:
            out["action_effects"][0]["shift"] = [4, 4, 4]

    alt_sid = new_sim()
    t = Counting(alter=milder)
    sim.run_round(alt_sid, transport=t), sim.approve(alt_sid), sim.run_round(alt_sid, transport=t)
    a1 = sim.read(sim.rdir(base_sid, 2) / "action.json")["text"]
    b1 = sim.read(sim.rdir(alt_sid, 2) / "action.json")["text"]
    assert a1 != b1  # a different round-1 world leads to a different company response
    assert final(base_sid, 2)["metrics"] != final(alt_sid, 2)["metrics"]


def test_approval_gate_and_no_duplicate_rounds(env):
    sid = new_sim()
    sim.run_round(sid)
    with pytest.raises(sim.SimError, match="approval"):
        sim.run_round(sid)
    with pytest.raises(sim.SimError, match="overwrite"):
        sim.write_new(sim.rdir(sid, 1) / "final_world_state.json", {})
    with pytest.raises(sim.SimError, match="five accepted rounds"):
        sim.compare(sid)


def test_human_modification_is_recorded_and_requantified(env):
    sid = new_sim()
    sim.run_round(sid)
    sim.approve(sid, action="Keep the surcharge but cap it at 8% for utilities", note="CFO view")
    ev = sim.decisions(sid)[-1]
    assert ev["modified"] and ev["action"]["param_shifts"] == {} and ev["action"]["original"]
    sim.run_round(sid)
    assert sim.read(sim.rdir(sid, 2) / "action.json")["text"].startswith("Keep the surcharge")


def test_resume_after_interruption_does_not_repeat_stages(env):
    sid = new_sim()
    out = sim.run_round(sid, transport=Counting(fail_at=(1, "gen")))
    assert "INTERRUPTED" in out
    t = Counting()
    assert "complete" in sim.run_round(sid, transport=t)
    assert t.calls == [(1, "gen"), (1, "ver"), (1, "coach")]


def test_verifier_fail_gets_one_correction_then_pauses(env):
    def fail(stage, job, out):
        if stage == "ver":
            out.update(verdict="FAIL", findings=[{"agent": "updater", "severity": "major", "issue": "double counted"}])

    sid = new_sim()
    t = Counting(alter=fail)
    out = sim.run_round(sid, transport=t)
    assert "PAUSED" in out and sim.read(sim.sim_path(sid) / "manifest.json")["status"] == "needs_human"
    assert t.calls == [(1, s) for s in ("res", "updater", "gen", "ver", "updater", "gen", "ver")]
    assert not (sim.rdir(sid, 1) / "final_world_state.json").exists()  # nothing invalid propagates
    with pytest.raises(sim.SimError, match="accept-failed"):
        sim.run_round(sid)
    assert "complete" in sim.run_round(sid, accept_failed=True, transport=Counting())
    assert sim.decisions(sid)[-1]["type"] == "accept_failed_verification"


def test_transition_rejects_double_counting_and_foreign_levers():
    w = sw.initial_world("srs-1")
    res = {"reactions": [{"id": "R1-1", "actor": "tallgrass"}]}
    upd = {"changes": [
        {"id": "C1", "source": "R1-1", "param": "us_share_gain_pts", "shift": [-0.1, -0.1, -0.1]},
        {"id": "C2", "source": "R1-1", "param": "us_share_gain_pts", "shift": [-0.1, -0.1, -0.1]},  # same pair
        {"id": "C3", "source": "R1-1", "param": "us_duty_rate_pct", "shift": [1, 1, 1]},  # not Tallgrass's lever
        {"id": "C4", "source": "ACT-1", "param": "sep_surcharge_pct", "shift": [5, 5, 5]},  # action effect in changes
    ]}
    new, tr = sw.apply_transition(w, {"text": "x", "param_shifts": {"sep_surcharge_pct": [12, 12, 12]}}, res, upd)
    assert [x["id"] for x in tr["rejected"]] == ["C2", "C3", "C4"]
    assert new["params"]["base"]["sep_surcharge_pct"] == 12
    # Re-applying the same proposal to the new world changes nothing: the ids are in the ledger.
    w2 = sw.advance(new)
    w2["round"] = 2
    _, tr2 = sw.apply_transition(w2, {"text": "y", "param_shifts": {}}, res, {"changes": upd["changes"][:1]})
    assert tr2["rejected"][0]["reason"].startswith("missing id, or already applied")


def test_validate_stamps_and_rejects_wrong_ids():
    out = {"reactions": [{"id": "R1-1"}]}
    assert sw.validate("res", out, "srs-1", 1) is None and out["simulation_id"] == "srs-1"
    assert "expected" in sw.validate("res", {"simulation_id": "srs-2", "reactions": [{"id": "a"}]}, "srs-1", 1)
    assert "unique id" in sw.validate("res", {"reactions": [{"id": "a"}, {"id": "a"}]}, "srs-1", 1)


def test_server_routes_srs_jobs(monkeypatch, tmp_path):
    monkeypatch.setattr(server.c, "ROLE", "responder")
    monkeypatch.setattr(server.c, "DATA_DIR", tmp_path)
    assert "SRS unknown" in server.handle_message("srs-status abc-1")  # not the cycle 'status' path
    assert "SRS jobs only" in server.handle_message("run one cycle")
    assert "bad job id" in server.handle_message("srs ../etc")
    _, out, _ = srs.job_paths("abc-1")
    out.parent.mkdir(parents=True)
    out.write_text("{}")
    assert "SRS done" in server.handle_message("srs abc-1")  # an existing output is never paid for twice


def _job(stage, payload):
    return {"job_id": "x", "simulation_id": "srs-1", "round": 3, "stage": stage, "corrections": None, "payload": payload}


def test_fit_compacts_least_harmful_first_and_keeps_pivotal_data():
    hist = [{"round": n, "action": f"action {n}", "verdict": "PASS", "next_action": "a",
             "open_verifier_conditions": [f"condition {n}"], "reactions": ["x" * 3000]} for n in (1, 2)]
    payload = {"objective": "o" * 50, "action": {"text": "A" * 900}, "history": hist,
               "case_context": "## Open decisions\nkeep\n## Recent events\n" + "e" * 4000, "blob": "b" * 22000}
    job = _job("gen", payload)
    sim.fit(job)
    p, steps = job["payload"], job["input_compaction"]
    assert steps[0] == "JSON whitespace removed" and len(steps) >= 2
    assert sim.job_cost(job, p, True) <= sim.CYCLE_CAP["gen"]
    # pivotal data survives every step
    assert p["action"]["text"] == "A" * 900 and [r["open_verifier_conditions"] for r in p["history"]] == [["condition 1"], ["condition 2"]]
    assert "reactions" not in p["history"][0]  # older detail goes first


def test_fit_refuses_only_when_nothing_fits():
    job = _job("gen", {"action": {"text": "A" * 60000}})  # pivotal and too big: never cut, so refuse
    with pytest.raises(sim.SimError, match="even after every compaction step"):
        sim.fit(job)


def test_agent_llm_call_compacts_instead_of_stopping(monkeypatch, tmp_path):
    from agents import common as c
    monkeypatch.setattr(c, "MOCK", True)
    monkeypatch.setattr(c, "DATA_DIR", tmp_path)
    monkeypatch.setattr(c, "MAX_TOKENS", 1000)
    monkeypatch.setattr(c, "CYCLE_BUDGET_USD", (30000 / 3 * c.PRICE_IN + 1000 * c.PRICE_OUT) / 1e6)
    b = c.Budget("generator")
    big = json.dumps({"k": ["v" * 50] * 400}, indent=40)  # ~38k chars; ~22k without indentation
    assert c.ask_json(b, "sys", big, {"ok": 1}) == {"ok": 1}
    assert c.last_compaction == ["whitespace"]
    with pytest.raises(c.BudgetExceeded, match="after every compaction step"):
        c.ask_json(b, "sys", "z" * 40000, {"ok": 1})


def test_agent_run_completes_all_rounds_and_comp_without_gates(env):
    out = sim.auto(ACTION, mock=True)
    sid = sorted(p.name for p in sim.SIM_DIR.iterdir())[-1]
    assert out.startswith("AGENT-RUN DONE")
    assert (sim.OUT_DIR / sid / "executive_summary.md").exists()
    ds = sim.decisions(sid)
    assert [d["type"] for d in ds] == ["approve"] * 4 + ["approve_compare"]
    assert all(d["approved_by"].startswith("agent-run") for d in ds)  # the record shows who approved
    for n in range(2, 6):  # the feedback loop is the same as with manual gates
        assert sim.read(sim.rdir(sid, n) / "initial_world_state.json")["params"] == final(sid, n - 1)["params"]


def test_agent_run_stops_for_a_human_and_resumes(env):
    def fail(stage, job, out):
        if stage == "ver" and job["round"] == 2:
            out.update(verdict="FAIL", findings=[{"agent": "gen", "severity": "major", "issue": "x"}])

    out = sim.auto(ACTION, mock=True, transport=Counting(alter=fail))
    sid = sorted(p.name for p in sim.SIM_DIR.iterdir())[-1]
    assert out.startswith("AGENT-RUN STOPPED in round 2") and "PAUSED" in out
    assert sim.read(sim.sim_path(sid) / "manifest.json")["status"] == "needs_human"
    assert "needs a person" in sim.auto(sid)  # a resume never skips the human decision
    sim.run_round(sid, accept_failed=True, transport=Counting())
    assert sim.auto(sid).startswith("AGENT-RUN DONE")


def test_agent_run_spend_cap(env):
    out = sim.auto(ACTION, mock=True, max_cost=0)  # the cap is checked before every step, so nothing runs
    assert "reached the $0.00 cap" in out


def _fake_lock(sid, pid, started=None):
    import socket
    p = sim.lock_path(sid)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"pid": pid, "host": socket.gethostname(), "started": started or sim.now()}))


def _dead_pid():
    import subprocess, sys as _sys
    proc = subprocess.Popen([_sys.executable, "-c", "pass"])
    proc.wait()
    return proc.pid


def test_clean_runs_leave_no_lock(env):
    sid = new_sim()
    sim.run_round(sid)
    assert not sim.lock_path(sid).exists()
    sim.approve(sid)
    assert sim.auto(sid, mock=True).startswith("AGENT-RUN DONE")  # auto re-enters run_round and compare
    assert not sim.lock_path(sid).exists() and json.loads(sim.status(sid))["running_in"] is None


def test_second_run_is_refused_before_anything_is_sent(env):
    import os
    sid = new_sim()
    _fake_lock(sid, os.getppid())  # a live process that isn't us
    t = Counting()
    with pytest.raises(sim.SimError, match="already running"):
        sim.run_round(sid, transport=t)
    with pytest.raises(sim.SimError, match="already running"):
        sim.auto(sid, mock=True)
    assert t.calls == [] and sim.lock_path(sid).exists()  # nothing sent; the other run's lock is untouched
    assert json.loads(sim.status(sid))["running_in"]["pid"] == os.getppid()


def test_stale_locks_are_cleared_automatically(env):
    sid = new_sim()
    _fake_lock(sid, _dead_pid())  # the process that held it is gone (crash, kill)
    assert "complete" in sim.run_round(sid)
    sim.approve(sid)
    import os
    _fake_lock(sid, os.getppid(), started="2026-01-01T00:00:00+00:00")  # alive but older than LOCK_STALE_HOURS
    assert "complete" in sim.run_round(sid)
    assert not sim.lock_path(sid).exists()


def test_lock_is_released_after_failures(env):
    sid = new_sim()
    assert "INTERRUPTED" in sim.run_round(sid, transport=Counting(fail_at=(1, "res")))
    assert not sim.lock_path(sid).exists()
    sim.run_round(sid)
    with pytest.raises(sim.SimError, match="approval"):  # an error raised inside the lock also releases it
        sim.run_round(sid)
    assert not sim.lock_path(sid).exists()


def test_unlock(env):
    import os
    sid = new_sim()
    _fake_lock(sid, os.getppid())
    with pytest.raises(sim.SimError, match="live process"):
        sim.unlock(sid)
    assert "cleared" in sim.unlock(sid, force=True) and not sim.lock_path(sid).exists()
