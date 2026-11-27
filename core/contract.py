"""THE SHARED INTERFACE between Workstream A (core) and Workstream B (UI).

Both people depend on this file. Change it only together and in a small,
dedicated commit. Everything else is owned by one person.

The UI calls `get_runner()(Query(...))` and renders the `Result`.
Reshape Query/Result once the challenge is known.
"""
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Query:
    text: str
    options: dict = field(default_factory=dict)  # e.g. {"model": "openai/gpt-5.6-sol"}


@dataclass
class Source:
    title: str
    url: str = ""
    snippet: str = ""


@dataclass
class Result:
    answer: str  # main LLM output (markdown OK)
    sources: list[Source] = field(default_factory=list)
    data: dict = field(default_factory=dict)  # raw/structured data for charts/tables
    error: str = ""  # non-empty means show an error state


Runner = Callable[[Query], Result]


def get_runner(mock: bool | None = None) -> Runner:
    """Mock runner if mock=True (default: USE_MOCK from .env), else the real pipeline."""
    from core import config

    if config.USE_MOCK if mock is None else mock:
        from core.mock import run
    else:
        from core.pipeline import run
    return run
