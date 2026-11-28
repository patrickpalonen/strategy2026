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


# ── Strategic Response Simulation (SRS) ─────────────────────────────────────
# Blueprint: drafts/pp-srs-blueprint.md §5. The UI calls get_simulator()(SimulationRequest(...))
# and renders the SimulationResult. Every number is a Metric with a `kind` label.
from typing import Literal  # noqa: E402

Kind = Literal["FACT", "DERIVED", "ASSUMPTION", "AI_HYPOTHESIS", "SIMULATED"]


@dataclass
class Metric:
    key: str
    label: str
    value: float
    unit: str  # "EUR M", "%", "h/week", "pts", "share"
    kind: Kind
    low: float | None = None  # range when assumptions/AI shifts are uncertain
    high: float | None = None
    source: str = ""  # CSV/README fact, or the formula it comes from


@dataclass
class Reaction:
    actor: str  # actor id from srs_config.json
    actor_name: str
    side: str  # "outside" | "inside"
    action: str  # what they do, one or two sentences
    stance: int  # -2 (hostile to the move) .. +2 (supportive)
    intensity: int  # 1 (minor) .. 3 (major)
    because: str  # the data fact it rests on (CSV/README citation)
    param_shifts: dict[str, list[float]] = field(default_factory=dict)  # param -> [low, base, high] change
    verdict: str = "ok"  # VER: "ok" | "qualified" | "rejected"
    ver_note: str = ""


@dataclass
class Round:
    n: int
    period: str
    event: str | None  # surprise event text, if any
    reactions: list[Reaction]
    company_response: dict  # {"action", "rationale", "param_shifts"}
    state: list[Metric]  # world state after this round (SIMULATED)
    flags: list[str] = field(default_factory=list)  # VER notes, tripwires that fired


@dataclass
class AlternativeRun:
    id: str  # "A" | "B" | "C"
    name: str
    policy: str
    rounds: list[Round]
    outcome: list[Metric]  # headline metrics after the last round
    broken_assumptions: list[str] = field(default_factory=list)
    contingencies: list[str] = field(default_factory=list)
    triggers: list[dict] = field(default_factory=list)  # {signal, instrument_id, threshold, action}
    error: str = ""


@dataclass
class SimulationRequest:
    company: str = "vireon"
    alternatives: list[str] = field(default_factory=lambda: ["A", "B", "C"])
    assumptions: dict[str, str] = field(default_factory=dict)  # assumption key -> "low" | "base" | "high"
    surprise: bool = True  # inject the scripted round-2 event
    rounds: int = 3
    options: dict = field(default_factory=dict)  # e.g. {"replay": True}


@dataclass
class SimulationResult:
    move: str
    initial_state: list[Metric]
    alternatives: list[AlternativeRun]
    comparison: dict = field(default_factory=dict)  # {"ranking", "recommendation_md", "summary_md", "breakeven"}
    cost_usd: float = 0.0
    error: str = ""  # non-empty means show an error state


Simulator = Callable[[SimulationRequest], SimulationResult]


def get_simulator(mock: bool | None = None) -> Simulator:
    """Replay of a recorded run if mock=True (default: USE_MOCK from .env), else the live simulation."""
    from core import config

    if config.USE_MOCK if mock is None else mock:
        from core.mock import simulate
    else:
        from core.simulation import simulate
    return simulate
