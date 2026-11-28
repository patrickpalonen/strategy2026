"""Runs the Streamlit app headlessly. No keys, no paid calls."""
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


def test_rehearsal_runs_end_to_end():
    """Rehearsal mode + Get insight starts `agents.sim auto --mock` and ends on the insight page."""
    before = _sims()
    at = _app().run()
    at.toggle(key="rehearsal").set_value(True).run()
    at.text_input(key="q").input(MOVE)
    _get_insight(at)
    assert not at.exception
    new = []
    try:
        for _ in range(30):
            time.sleep(1)
            new = [p for p in _sims() if p not in before]
            if new and (ROOT / "outputs" / new[0].name / "executive_summary.md").exists():
                break
        assert new and new[0].name.endswith("-mock")
        at.query_params["sim"] = new[0].name
        at.run()
        assert not at.exception
        assert len(at.tabs) >= 6  # + Opportunities for runs made after v1.46
    finally:
        for p in new:  # leave no rehearsal records behind
            shutil.rmtree(p, ignore_errors=True)
            shutil.rmtree(ROOT / "outputs" / p.name, ignore_errors=True)
