"""Real Eevo key check using the FREE receipts endpoint (GET /api/v1/receipts). Costs nothing.

Never runs as part of plain `pytest`. Run it explicitly with:
    pytest -m live -s
Needs EEVO_API_KEY in .env. Ignores EEVO_USE_MOCK.
"""
import pytest

from core import config, eevo


@pytest.mark.live
def test_eevo_key_works():
    if not config.eevo_key_is_set():
        pytest.skip("EEVO_API_KEY is not set in .env")
    n = eevo.check_key()
    print(f"\nEevo OK: key accepted ({n} receipts on the account)")
