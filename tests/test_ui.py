"""Runs the Streamlit app headlessly in replay mode (no API keys needed)."""
from streamlit.testing.v1 import AppTest

from core import config


def _app(monkeypatch):
    monkeypatch.setattr(config, "USE_MOCK", True)
    return AppTest.from_file("../app/streamlit_app.py", default_timeout=20).run()


def test_app_renders_all_three_tabs_from_replay(monkeypatch):
    at = _app(monkeypatch)
    assert not at.exception
    assert not at.error
    assert len(at.tabs) == 3
    text = " ".join(m.value for m in at.markdown)
    assert "Round 2" in text  # rehearsal timeline
    assert "Recommendation" in text  # compare & decide
    assert len(at.metric) > 10


def test_rerun_without_surprise(monkeypatch):
    at = _app(monkeypatch)
    at.toggle(key="surprise").set_value(False).run()
    at.button[0].click().run()
    assert not at.exception
    assert not at.error
    assert not any("⚡" in w.value for w in at.warning)  # no surprise banner
