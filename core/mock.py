"""Fake runner so the UI can be built before the real pipeline exists.
Keep its output shape identical to core/pipeline.py."""
import time

from core.contract import Query, Result, Source


def run(query: Query) -> Result:
    time.sleep(0.5)  # simulate latency so loading states are visible
    return Result(
        answer=f"**Mock answer** for: _{query.text}_\n\n- Point one\n- Point two",
        sources=[Source(title="Example source", url="https://example.com", snippet="…")],
        data={"series": [{"x": i, "y": i * i} for i in range(10)]},
    )
