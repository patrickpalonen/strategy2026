"""GeneratorAgent: writes ONE Strategic Response Simulation per cycle and stores it as a draft.

Reads:  agents/generator/rulebook.md (fixed), prompt.md (coached) and task.md on main
Writes: drafts/agent-<cycle>.md on branch agent/generator (its own branch only)
Never sees: the answer key, the Verifier's results, the Coach's reasoning.
"""
import json
import re

from agents import common as c

MOCK_IDEA = {
    "title": "Mock simulation: spearhead budget under the 15% US separator tariff",
    "move": "Commit the EUR 6M 2027 spearhead budget while the US tariff response is open.",
    "summary": "Mock rehearsal of alternatives A, B and C over two rounds. Not a forecast.",
    "baseline": [{"fact": "11 open US separator orders, EUR 6.2M list; margin 31% -> 18% at 15% duty",
                  "source": "us_separator_orders_open.csv"}],
    "alternatives": [{"id": "A", "name": "Southeast Asia all-in", "tariff_response": "Hold US prices"},
                     {"id": "B", "name": "US spearhead", "tariff_response": "Surcharge plus local assembly"}],
    "rounds": [{"round": n, "period": f"Round {n}", "surprise": "none",
                "by_alternative": [{"alternative": a, "reactions": [{"actor": "Harbor Ridge", "reaction": "Mock",
                                                                     "why": "Mock incentive"}],
                                    "world_update": "Mock [SIMULATED]", "company_response": "Mock"}
                                   for a in ("A", "B")]} for n in (1, 2)],
    "comparison": [{"alternative": a, "financials": "Mock [CALC]", "feasibility": "Mock", "main_risk": "Mock"}
                   for a in ("A", "B")],
    "sensitivities": [{"assumption": "us-tariff", "break_even": "Mock", "if_wrong": "Mock"}],
    "recommendation": "Mock recommendation.",
    "signals_to_watch": ["US duty rate below 6%"],
    "limitations": ["Mock data only."],
}

OUTPUT_FORMAT = (
    'Return JSON: {"title": str, "move": str, "summary": str, '
    '"baseline": [{"fact": str, "source": str}], '
    '"alternatives": [{"id": str, "name": str, "tariff_response": str}], '
    '"rounds": [{"round": int, "period": str, "surprise": str, "by_alternative": [{"alternative": str, '
    '"reactions": [{"actor": str, "reaction": str, "why": str (incentive and trigger)}], '
    '"world_update": str, "company_response": str}]}], '
    '"comparison": [{"alternative": str, "financials": str, "feasibility": str, "main_risk": str}], '
    '"sensitivities": [{"assumption": str, "break_even": str, "if_wrong": str}], '
    '"recommendation": str, "signals_to_watch": [str], "limitations": [str]}')


def render(idea: dict) -> str:
    """Readable markdown for the team; the verifier reads the JSON block."""
    out = [f"## Move\n{idea['move']}", "## Baseline facts"]
    out += [f"- {b.get('fact')} ({b.get('source')})" for b in idea.get("baseline", [])]
    out.append("## Alternatives")
    out += [f"- **{a['id']}. {a['name']}:** {a.get('tariff_response', '')}" for a in idea["alternatives"]]
    for r in idea["rounds"]:
        out.append(f"## Round {r.get('round')}: {r.get('period', '')}\nSurprise: {r.get('surprise', 'none')}")
        for b in r["by_alternative"]:
            out.append(f"### {b.get('alternative')}")
            out += [f"- {x.get('actor')}: {x.get('reaction')} (why: {x.get('why')})" for x in (b.get("reactions") or []) if isinstance(x, dict)]
            out.append(f"- World: {b.get('world_update')}\n- Response: {b.get('company_response')}")
    out.append("## Comparison")
    out += [f"- **{x.get('alternative')}:** {x.get('financials')} Feasibility: {x.get('feasibility')} "
            f"Risk: {x.get('main_risk')}" for x in idea["comparison"]]
    out.append("## Sensitivities")
    out += [f"- {x.get('assumption')}: break-even {x.get('break_even')}; if wrong: {x.get('if_wrong')}"
            for x in idea["sensitivities"]]
    out.append(f"## Recommendation\n{idea.get('recommendation', '')}")
    out.append("## Signals to watch\n" + "\n".join(f"- {x}" for x in idea.get("signals_to_watch", [])))
    out.append("## Limitations\n" + "\n".join(f"- {x}" for x in idea["limitations"]))
    return "\n\n".join(out)


def run_cycle() -> str:
    budget = c.Budget("generator")
    budget.start_cycle()
    c.sync("generator")

    prompt = c.read_file(f"origin/{c.BASE_BRANCH}", c.PROMPT_PATH)
    task = c.read_file(f"origin/{c.BASE_BRANCH}", c.TASK_PATH) or "(no task given)"
    rulebook = c.read_file(f"origin/{c.BASE_BRANCH}", c.RULEBOOK_PATH) or ""
    if not prompt:
        raise RuntimeError(f"{c.PROMPT_PATH} not found on {c.BASE_BRANCH}")
    m = re.search(r"^Version:\s*(\d+)", prompt, re.M)
    version = int(m.group(1)) if m else 1

    system = f"{rulebook}\n\n{prompt}" if rulebook else prompt
    idea = c.ask_json(budget, system=system, prompt=f"Task:\n{task}\n\n{OUTPUT_FORMAT}", mock_reply=MOCK_IDEA)
    problem = c.valid_idea(idea)
    if problem:
        raise RuntimeError(f"Generator output rejected before saving: {problem}")

    cycle = c.cycle_id()
    path = f"drafts/agent-{cycle}.md"
    body = (f"# {idea['title']}\n\n"
            f"- Cycle: `{cycle}`\n- Generator prompt version: {version}\n\n"
            f"{idea.get('summary', '')}\n\n{render(idea)}\n\n"
            f"## Machine-readable\n```json\n{json.dumps({'cycle': cycle, 'generator_version': version, 'idea': idea}, indent=2)}\n```\n")

    branch = c.BRANCHES["generator"]
    c.start_branch(branch)
    (c.WORKDIR / "drafts").mkdir(exist_ok=True)
    (c.WORKDIR / path).write_text(body, encoding="utf-8")
    sha = c.commit_and_push(branch, [path], f"generator: draft {cycle} (prompt v{version})")
    return f"Draft {path} pushed to {branch} ({sha[:7]}). Spent ${budget.spent:.3f}."
