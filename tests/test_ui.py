"""Runs the Streamlit app headlessly. No keys, no paid calls."""
import shutil
import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

from core import config

ROOT = Path(__file__).resolve().parents[1]
RECORDED = "srs-20261128T185910Z"  # a committed live run with COMP-AGENT deliverables


def _app(monkeypatch):
    monkeypatch.setattr(config, "USE_MOCK", True)
    return AppTest.from_file("../app/streamlit_app.py", default_timeout=20)


def test_home_shows_search_and_get_insight(monkeypatch):
    at = _app(monkeypatch).run()
    assert not at.exception
    assert at.text_input(key="q") is not None
    assert any(b.label == "Get insight" for b in at.button)


def test_recorded_insight_renders(monkeypatch):
    at = _app(monkeypatch)
    at.query_params["sim"] = RECORDED
    at.run()
    assert not at.exception
    assert not at.error
    assert len(at.metric) == 4
    assert len(at.tabs) == 6


def test_free_rehearsal_runs_end_to_end(monkeypatch):
    """Get insight in Free rehearsal starts `agents.sim auto --mock` and ends on the insight page."""
    before = set((ROOT / "simulation_rounds").glob("srs-*"))
    at = _app(monkeypatch).run()
    at.text_input(key="q").input("Vireon raises US separator prices by 8% to offset the new tariffs.")
    at.button[0].click().run()  # the form's Get insight
    assert not at.exception
    new = []
    try:
        for _ in range(30):
            time.sleep(1)
            new = [p for p in (ROOT / "simulation_rounds").glob("srs-*") if p not in before]
            if new and (ROOT / "outputs" / new[0].name / "executive_summary.md").exists():
                break
        assert new and new[0].name.endswith("-mock")
        at.query_params["sim"] = new[0].name
        at.run()
        assert not at.exception
        assert len(at.tabs) == 6
    finally:
        for p in new:  # leave no rehearsal records behind
            shutil.rmtree(p, ignore_errors=True)
            shutil.rmtree(ROOT / "outputs" / p.name, ignore_errors=True)
