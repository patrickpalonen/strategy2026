"""Fake runner so the UI can be built before the real pipeline exists.
Keep its output shape identical to core/pipeline.py."""
import json
import time
from pathlib import Path

from core.contract import Query, Result, SimulationRequest, SimulationResult, Source


def run(query: Query) -> Result:
    time.sleep(0.5)  # simulate latency so loading states are visible
    return Result(
        answer=f"**Mock answer** for: _{query.text}_\n\n- Point one\n- Point two",
        sources=[Source(title="Example source", url="https://example.com", snippet="…")],
        data={"series": [{"x": i, "y": i * i} for i in range(10)]},
    )


# ── Strategic Response Simulation: replay a recorded run through the real engine ──
SCRIPT = Path(__file__).resolve().parent.parent / "data" / "fixtures" / "vireon_srs_script.json"


def replay_ask(script: dict):
    """An `ask` that returns recorded role replies (empty reply if a key is missing)."""

    def ask(role, key, system, prompt):
        return json.loads(json.dumps(script.get(key, {})))  # deep copy

    return ask


def simulate(request: SimulationRequest) -> SimulationResult:
    """Same shape as core.simulation.simulate, with no API calls: recorded replies, real engine numbers."""
    from core import simulation

    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    return simulation.simulate(request, ask=replay_ask(script))
