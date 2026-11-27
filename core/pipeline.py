"""Real implementation of the contract: (optionally) fetch data, then ask the LLM.
Owned by Workstream A. Must return the same shape as core/mock.py."""
import json

from core import llm, prompts
from core.contract import Query, Result


def run(query: Query) -> Result:
    try:
        # TODO(A): fetch challenge data, e.g. data = data_api.get("partner", "/endpoint", {"q": query.text}),
        # or use core/eevo.py (classify / rank / decide) once the challenge is known.
        data: dict = {}
        answer = llm.ask(
            prompt=prompts.load("user", question=query.text, data=json.dumps(data, indent=2) if data else "(none)"),
            system=prompts.load("system"),
            model=query.options.get("model"),
        )
        return Result(answer=answer, data=data)
    except Exception as e:  # surface errors to the UI instead of crashing the demo
        return Result(answer="", error=f"{type(e).__name__}: {e}")
