"""Real OpenRouter connectivity check: ONE tiny request (~20 tokens, a fraction of a cent).

Never runs as part of plain `pytest`. Run it explicitly with:
    pytest -m live -s
Needs OPENROUTER_API_KEY in .env. Test another model: OPENROUTER_MODEL=~openai/gpt-sol-latest pytest -m live -s
"""
import pytest

from core import config, llm


@pytest.mark.live
def test_openrouter_connectivity():
    if not config.openrouter_key_is_set():
        pytest.skip("OPENROUTER_API_KEY is not set in .env")
    info = llm.check_connection()
    print(f"\nOpenRouter OK: {info['requested_model']} → {info['resolved_model']}, "
          f"reply={info['reply']!r}, tokens={info['total_tokens']}")
    assert info["reply"]
