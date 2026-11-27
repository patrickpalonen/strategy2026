"""Runs the Streamlit app headlessly in mock mode (no API keys needed)."""
from streamlit.testing.v1 import AppTest

from core import config


def test_app_renders_mock_answer(monkeypatch):
    monkeypatch.setattr(config, "USE_MOCK", True)
    at = AppTest.from_file("../app/streamlit_app.py", default_timeout=10).run()
    assert not at.exception
    at.text_area[0].input("test question").run()
    at.button[0].click().run()
    assert not at.exception
    assert not at.error
    assert any("Mock answer" in m.value for m in at.markdown)
