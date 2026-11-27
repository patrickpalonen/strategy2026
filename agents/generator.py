"""GeneratorAgent: brainstorms ONE idea per cycle and stores it as a draft.

Reads:  agents/generator/prompt.md and agents/generator/task.md on main
Writes: drafts/agent-<cycle>.md on branch agent/generator (its own branch only)
Never sees: the answer key, the Verifier's results, the Coach's reasoning.
"""
import json
import re

from agents import common as c

MOCK_IDEA = {
    "title": "Mock idea: one-page decision memo for the challenge",
    "summary": "Turn the challenge brief into a one-page memo with the problem, options and a recommendation.",
    "rules": [
        {"rule": "State the customer's problem in one sentence with a number.",
         "reason": "Judges score business impact; a number makes it measurable.",
         "job": "Write the problem statement."},
        {"rule": "Compare at least two options before recommending one.",
         "reason": "Shows the recommendation was chosen, not assumed.",
         "job": "List options with one pro and one con each."},
    ],
}

OUTPUT_FORMAT = ('Return JSON: {"title": str, "summary": str, "rules": '
                 '[{"rule": str, "reason": str (why this rule exists), "job": str (the clear job it does)}]}')


def run_cycle() -> str:
    budget = c.Budget("generator")
    budget.start_cycle()
    c.sync("generator")

    prompt = c.read_file(f"origin/{c.BASE_BRANCH}", c.PROMPT_PATH)
    task = c.read_file(f"origin/{c.BASE_BRANCH}", c.TASK_PATH) or "(no task given)"
    if not prompt:
        raise RuntimeError(f"{c.PROMPT_PATH} not found on {c.BASE_BRANCH}")
    m = re.search(r"^Version:\s*(\d+)", prompt, re.M)
    version = int(m.group(1)) if m else 1

    idea = c.ask_json(budget, system=prompt, prompt=f"Task:\n{task}\n\n{OUTPUT_FORMAT}", mock_reply=MOCK_IDEA)
    problem = c.valid_idea(idea)
    if problem:
        raise RuntimeError(f"Generator output rejected before saving: {problem}")

    cycle = c.cycle_id()
    path = f"drafts/agent-{cycle}.md"
    rules_md = "\n".join(f"{i}. **{r['rule']}**\n   - Reason: {r['reason']}\n   - Job: {r['job']}"
                         for i, r in enumerate(idea["rules"], 1))
    body = (f"# {idea['title']}\n\n"
            f"- Cycle: `{cycle}`\n- Generator prompt version: {version}\n\n"
            f"{idea.get('summary', '')}\n\n## Rules\n{rules_md}\n\n"
            f"## Machine-readable\n```json\n{json.dumps({'cycle': cycle, 'generator_version': version, 'idea': idea}, indent=2)}\n```\n")

    branch = c.BRANCHES["generator"]
    c.start_branch(branch)
    (c.WORKDIR / "drafts").mkdir(exist_ok=True)
    (c.WORKDIR / path).write_text(body, encoding="utf-8")
    sha = c.commit_and_push(branch, [path], f"generator: draft {cycle} (prompt v{version})")
    return f"Draft {path} pushed to {branch} ({sha[:7]}). Spent ${budget.spent:.3f}."
