"""Runs the Streamlit app headlessly. No keys, no paid calls."""
import json
import shutil
import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
RECORDED = "srs-20261128T185910Z"  # a committed live run with COMP-AGENT deliverables
MOVE = "Vireon raises US separator prices by 8% to offset the new tariffs."


def _app():
    return AppTest.from_file("../app/streamlit_app.py", default_timeout=20)


def _sims():
    return set((ROOT / "simulation_rounds").glob("srs-*"))


def _get_insight(at):
    next(b for b in at.button if b.label == "Get insight").click().run()


def test_home_shows_search_and_get_insight():
    at = _app().run()
    assert not at.exception
    assert at.text_input(key="q") is not None
    assert any(b.label == "Get insight" for b in at.button)
    assert at.toggle(key="rehearsal").value is False  # live agents are the default


def test_live_get_insight_asks_before_paying():
    """Live mode never starts a paid run on the first click: it shows a confirmation (or 'offline')."""
    before = _sims()
    at = _app().run()
    at.text_input(key="q").input(MOVE)
    _get_insight(at)
    assert not at.exception
    assert any(b.label == "Start live simulation" for b in at.button) or at.error
    assert _sims() == before


def test_recorded_insight_renders():
    at = _app()
    at.query_params["sim"] = RECORDED
    at.run()
    assert not at.exception
    assert not at.error
    assert len(at.metric) == 4
    assert len(at.tabs) >= 6  # + Opportunities for runs made after v1.46


def _md(at) -> str:
    return " ".join(m.value for m in at.markdown)


def test_obtaining_insight_box_while_agents_run():
    """A running simulation shows the pop-up box: drum, ripples, 'Obtaining insight' with looping dots, notify button."""
    sim = "srs-20990101T000000Z-mock"
    d, log = ROOT / "simulation_rounds" / sim, ROOT / "data" / "cache" / "agent-run" / "test-running.log"
    try:
        d.mkdir(parents=True)
        (d / "simulation_config.json").write_text(json.dumps({"initial_action": MOVE}), encoding="utf-8")
        (d / "manifest.json").write_text(json.dumps({"status": "running", "rounds": {}, "cost_usd": 0.0}), encoding="utf-8")
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(f"Simulation {sim} initialised (mock mode).\n", encoding="utf-8")
        at = _app()
        at.query_params["run"] = log.name
        at.run()
        assert not at.exception
        html = _md(at)
        assert "Obtaining insight" in html and 'class="dots"' in html and 'class="ripple' in html
        assert MOVE in html
    finally:
        shutil.rmtree(d, ignore_errors=True)
        log.unlink(missing_ok=True)


def test_rehearsal_runs_end_to_end():
    """Rehearsal + Get insight runs `agents.sim auto --mock`, then the ready screen, then View insight opens the insight."""
    before = _sims()
    at = _app().run()
    at.toggle(key="rehearsal").set_value(True).run()
    at.text_input(key="q").input(MOVE)
    _get_insight(at)
    assert not at.exception
    run = at.query_params.get("run")
    run = run[0] if isinstance(run, list) else run
    assert run, "Get insight did not start a run"
    new = []
    try:
        for _ in range(30):
            time.sleep(1)
            new = [p for p in _sims() if p not in before]
            if new and "AGENT-RUN DONE" in (ROOT / "data" / "cache" / "agent-run" / run).read_text(encoding="utf-8"):
                break
        assert new and new[0].name.endswith("-mock")
        at.run()  # what the 3-second refresh does once the agents finish
        assert not at.exception
        assert "Your insight is ready" in _md(at)
        next(b for b in at.button if b.label == "View insight").click().run()
        assert not at.exception
        assert len(at.tabs) >= 6  # + Opportunities for runs made after v1.46
    finally:
        for p in new:  # leave no rehearsal records behind
            shutil.rmtree(p, ignore_errors=True)
            shutil.rmtree(ROOT / "outputs" / p.name, ignore_errors=True)
