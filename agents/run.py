"""Run ONE cycle of one agent from the command line (handy locally and via `maritime exec`).

    AGENT_MOCK=1 AGENT_DATA_DIR=/tmp/gen python -m agents.run generator
"""
import sys

from agents import common as c


def run_role(role: str) -> str:
    if role == "generator":
        from agents.generator import run_cycle
    elif role == "verifier":
        from agents.verifier import run_cycle
    elif role == "coach":
        from agents.coach import run_cycle
    else:
        raise ValueError("role must be generator, verifier or coach")
    try:
        return run_cycle()
    except c.BudgetExceeded as e:
        return f"Stopped by spending limit: {e}"


if __name__ == "__main__":
    print(run_role(sys.argv[1] if len(sys.argv) > 1 else c.ROLE))
