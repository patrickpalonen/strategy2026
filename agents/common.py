"""Shared helpers for the three agents: settings, spending limits, LLM calls and git.

Each agent runs on its own Maritime VM with AGENT_ROLE = generator | verifier | coach.
Agents never share files directly: each pushes to its OWN branch and reads the others' branches.
"""
import base64
import datetime as dt
import json
import os
import re
import subprocess
from pathlib import Path

import openai

from core import config, llm

# ── Settings (read from the VM's environment) ────────────────
ROLE = os.getenv("AGENT_ROLE", "")
DATA_DIR = Path(os.getenv("AGENT_DATA_DIR", "/data"))  # Maritime persists /data
WORKDIR = Path(os.getenv("AGENT_WORKDIR", str(DATA_DIR / "work")))  # this agent's clone of the repo
GIT_REMOTE = os.getenv("GIT_REMOTE", "https://github.com/patrickpalonen/strategy2026.git")
GITHUB_REPO = os.getenv("GITHUB_REPO", "patrickpalonen/strategy2026")
GIT_TOKEN = os.getenv("GIT_TOKEN", "")
BASE_BRANCH = os.getenv("AGENT_BASE_BRANCH", "main")
MOCK = os.getenv("AGENT_MOCK", "1" if config.USE_MOCK else "0") == "1"  # fake LLM answers, no PR API

CYCLE_BUDGET_USD = float(os.getenv("CYCLE_BUDGET_USD", "0.25"))
DAILY_BUDGET_USD = float(os.getenv("DAILY_BUDGET_USD", "2"))
MAX_CYCLES_PER_DAY = int(os.getenv("MAX_CYCLES_PER_DAY", "24"))
MAX_TOKENS = int(os.getenv("AGENT_MAX_TOKENS", "1000"))
# Conservative prices (USD per 1M tokens) used to count spend; set them to your model's real price.
PRICE_IN = float(os.getenv("LLM_PRICE_IN_PER_M", "5"))
PRICE_OUT = float(os.getenv("LLM_PRICE_OUT_PER_M", "25"))

# Reasoning effort, sent to OpenRouter as reasoning.effort (it maps this to Anthropic's effort setting).
# Reasoning tokens count against AGENT_MAX_TOKENS and are billed as output, so the budget check covers them.
EFFORT = os.getenv("AGENT_REASONING_EFFORT", "high")
ALLOW_ESCALATION = os.getenv("AGENT_ALLOW_EFFORT_ESCALATION", "0") == "1"
EFFORTS = {"low", "medium", "high", "xhigh", "max"}  # Opus 5.5's supported efforts on OpenRouter


def reasoning_effort(override: str | None = None) -> str:
    """The effort to send. xhigh/max need an explicit opt-in (AGENT_ALLOW_EFFORT_ESCALATION=1)."""
    effort = (override or EFFORT).strip().lower()
    if effort not in EFFORTS:
        raise ValueError(f"AGENT_REASONING_EFFORT must be one of {sorted(EFFORTS)}, got '{effort}'.")
    if effort in ("xhigh", "max") and not ALLOW_ESCALATION:
        raise ValueError(f"Effort '{effort}' needs AGENT_ALLOW_EFFORT_ESCALATION=1 (explicit opt-in).")
    return effort

BRANCHES = {"generator": "agent/generator", "verifier": "agent/verifier"}
PROMPT_PATH = "agents/generator/prompt.md"
TASK_PATH = "agents/generator/task.md"
RULEBOOK_PATH = "agents/generator/rulebook.md"  # fixed scope and guidelines; the coach never changes it
RESULTS_PATH = "draft-results/draft-results.md"


# ── Spending limits ──────────────────────────────────────────

class BudgetExceeded(RuntimeError):
    """Raised before a call that would break a limit; the cycle stops and nothing is pushed."""


class Budget:
    """Per-cycle and per-day spending limits, kept in DATA_DIR/budget-<role>.json.

    Checked BEFORE every LLM call using a worst-case estimate, so a cycle can never
    overshoot CYCLE_BUDGET_USD. A file named STOP in DATA_DIR halts all cycles.
    """

    def __init__(self, role: str):
        self.path = DATA_DIR / f"budget-{role}.json"
        self.spent = 0.0
        today = dt.date.today().isoformat()
        try:
            state = json.loads(self.path.read_text())
        except (OSError, ValueError):
            state = {}
        self.state = state if state.get("date") == today else {"date": today, "spent": 0.0, "cycles": 0}

    def _save(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.state))

    def start_cycle(self):
        if (DATA_DIR / "STOP").exists():
            raise BudgetExceeded(f"STOP file found in {DATA_DIR}; remove it to run again.")
        if self.state["cycles"] >= MAX_CYCLES_PER_DAY:
            raise BudgetExceeded(f"Daily cycle limit reached ({MAX_CYCLES_PER_DAY}).")
        if self.state["spent"] >= DAILY_BUDGET_USD:
            raise BudgetExceeded(f"Daily budget reached (${self.state['spent']:.2f} of ${DAILY_BUDGET_USD:.2f}).")
        self.state["cycles"] += 1
        self._save()

    @staticmethod
    def estimate(prompt_chars: int, max_tokens: int) -> float:
        return (prompt_chars / 3 * PRICE_IN + max_tokens * PRICE_OUT) / 1_000_000  # ~3 chars per token, worst case

    def check(self, est: float):
        if self.spent + est > CYCLE_BUDGET_USD:
            raise BudgetExceeded(f"Next call (~${est:.3f}) would exceed the cycle budget (${CYCLE_BUDGET_USD:.2f}).")
        if self.state["spent"] + est > DAILY_BUDGET_USD:
            raise BudgetExceeded(f"Next call (~${est:.3f}) would exceed the daily budget (${DAILY_BUDGET_USD:.2f}).")

    def record(self, cost: float):
        self.spent += cost
        self.state["spent"] = round(self.state["spent"] + cost, 6)
        self._save()


def compact_text(text: str) -> str:
    """Lossless for meaning: drops indentation, trailing spaces and extra blank lines (JSON stays valid)."""
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


last_compaction: list[str] = []  # which compaction steps the last ask_json needed (for the record)


def fit_prompt(budget: Budget, system: str, prompt: str, shrink=None) -> tuple[str, str, float]:
    """GENERAL RULE for every agent: if a call's input would break a cost limit, compact the input step by step,
    most harmless first, and call as soon as it fits. Never cuts the output token cap, never raises a limit.

    Steps: 1) the original; 2) whitespace compaction (lossless); 3) `shrink()` variants, if the caller gives them:
    an iterable of (step name, prompt) ordered from least to most compact, each keeping the pivotal data.
    Returns (system, prompt, estimate). Raises BudgetExceeded only if even the most compact input won't fit.
    """
    global last_compaction
    floor = Budget.estimate(0, MAX_TOKENS)
    remaining = min(CYCLE_BUDGET_USD - budget.spent, DAILY_BUDGET_USD - budget.state["spent"])
    if floor > remaining:  # the output cap alone doesn't fit: no compaction can help
        budget.check(floor)
    tried, last_error = [], None

    def variants():
        yield "original", system, prompt
        yield "whitespace", compact_text(system), compact_text(prompt)
        for name, p in (shrink() if shrink else ()):
            yield name, compact_text(system), compact_text(p)

    for name, sys_text, p in variants():
        tried.append(name)
        est = Budget.estimate(len(sys_text) + len(p), MAX_TOKENS)
        try:
            budget.check(est)
        except BudgetExceeded as e:
            last_error = e
            continue
        last_compaction = tried[1:]  # empty when the original fitted
        return sys_text, p, est
    raise BudgetExceeded(f"{last_error} Input is still too large after every compaction step ({', '.join(tried[1:])}).")


def ask_json(budget: Budget, system: str, prompt: str, mock_reply: dict,
             model: str | None = None, effort: str | None = None, shrink=None) -> dict:
    """One budgeted LLM call that must return a JSON object. In mock mode returns mock_reply for free.

    The input is compacted until it fits the cost limits (fit_prompt), so an oversized input doesn't stop the agent.
    Sends reasoning.effort (AGENT_REASONING_EFFORT, or `effort`) and no temperature: Claude Opus 5.5
    doesn't support temperature, so it is omitted rather than relying on OpenRouter to drop it.
    """
    chosen_effort = reasoning_effort(effort)  # validate even in mock mode, so bad settings show up early
    system, prompt, est = fit_prompt(budget, system, prompt, shrink)
    if MOCK:
        budget.record(0.0)
        return json.loads(json.dumps(mock_reply))  # deep copy
    try:
        return llm.ask_json(prompt, system=system, model=model, max_tokens=MAX_TOKENS,
                            temperature=openai.NOT_GIVEN,
                            extra_body={"reasoning": {"effort": chosen_effort, "exclude": True}})
    finally:  # count the cost even if the reply was unusable
        u = llm.last_usage
        tokens_in, tokens_out = getattr(u, "prompt_tokens", None), getattr(u, "completion_tokens", None)
        cost = (tokens_in * PRICE_IN + tokens_out * PRICE_OUT) / 1_000_000 if tokens_in is not None and tokens_out is not None else est
        budget.record(cost)


# ── Git: each agent works in its own clone and pushes only to its own branch ──

class GitError(RuntimeError):
    pass


def _redact(text: str) -> str:
    return text.replace(GIT_TOKEN, "***") if GIT_TOKEN else text


def git(*args: str, cwd: Path | None = None) -> str:
    cmd = ["git"]
    if GIT_TOKEN and GIT_REMOTE.startswith("https://"):
        basic = base64.b64encode(f"x-access-token:{GIT_TOKEN}".encode()).decode()
        cmd += ["-c", f"http.extraheader=AUTHORIZATION: basic {basic}"]  # token never goes into the URL or .git/config
    proc = subprocess.run(cmd + list(args), cwd=cwd or WORKDIR, capture_output=True, text=True,
                          env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if proc.returncode != 0:
        raise GitError(_redact(f"git {args[0]} failed: {proc.stderr.strip() or proc.stdout.strip()}"))
    return proc.stdout.strip()


def sync(role: str):
    """Clone the repo once into WORKDIR, then fetch every branch."""
    if not (WORKDIR / ".git").exists():
        WORKDIR.parent.mkdir(parents=True, exist_ok=True)
        git("clone", "--quiet", GIT_REMOTE, str(WORKDIR), cwd=WORKDIR.parent)
    git("fetch", "--quiet", "--prune", "origin")
    git("config", "user.name", f"{role}-agent")
    git("config", "user.email", f"{role}-agent@users.noreply.github.com")


def remote_branch_exists(branch: str) -> bool:
    return bool(git("ls-remote", "--heads", "origin", branch))


def read_file(ref: str, path: str) -> str | None:
    try:
        return git("show", f"{ref}:{path}")
    except GitError:
        return None


def start_branch(branch: str, base: str | None = None):
    """Check out `branch` fresh: from its remote copy if it exists, else from `base` (default origin/main)."""
    start = f"origin/{branch}" if remote_branch_exists(branch) else (base or f"origin/{BASE_BRANCH}")
    git("checkout", "--quiet", "-B", branch, start)
    git("clean", "-fdq")


# READ-ONLY for every agent: the case data, the challenge sources and the answer key. Each agent may
# commit ONLY the files below, on ONLY its own branch; anything else is refused before commit.
ALLOWED_WRITES = {
    "agent/generator": re.compile(r"drafts/agent-[^/]+\.md"),
    "agent/verifier": re.compile(r"draft-results/draft-results\.md"),
    "agent/coach-": re.compile(r"agents/generator/prompt\.md|versions/README\.md"),
}
PROTECTED = ("data/", "resources/", "agents/generator/task.md", "agents/generator/rulebook.md")


def check_write_allowed(branch: str, paths: list[str]):
    """Raises unless every path is on this branch's allowlist and none is protected."""
    rule = next((rx for prefix, rx in ALLOWED_WRITES.items()
                 if branch == prefix or (prefix.endswith("-") and branch.startswith(prefix))), None)
    if rule is None:
        raise GitError(f"Agents may not commit to branch '{branch}'.")
    for p in paths:
        p = p.replace("\\", "/")
        if p.startswith(PROTECTED) or ".." in p.split("/") or not rule.fullmatch(p):
            raise GitError(f"Refused: '{p}' is read-only for agents on '{branch}'.")


def commit_and_push(branch: str, paths: list[str], message: str) -> str:
    """Commit the given paths and push the branch (never force). Returns the commit hash.
    Only allowlisted files are committed; the staged set is re-checked, so nothing else slips in."""
    check_write_allowed(branch, paths)
    git("add", *paths)
    check_write_allowed(branch, git("diff", "--cached", "--name-only").splitlines())
    git("commit", "--quiet", "-m", message)
    git("push", "--quiet", "origin", f"{branch}:{branch}")
    return git("rev-parse", "HEAD")


# ── Small helpers ────────────────────────────────────────────

def cycle_id() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def json_block(text: str) -> dict | None:
    """Extract the first ```json block from a markdown file."""
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    try:
        return json.loads(m.group(1)) if m else None
    except ValueError:
        return None


def load_instructions(name: str) -> str:
    return (Path(__file__).parent / name).read_text(encoding="utf-8")


def valid_idea(idea) -> str | None:
    """Returns a reason if the simulation draft doesn't match the required shape, else None."""
    if not isinstance(idea, dict):
        return "not a JSON object"
    for k in ("title", "move", "recommendation"):
        if not str(idea.get(k, "")).strip():
            return f"missing {k}"
    for k in ("alternatives", "rounds", "comparison", "sensitivities", "limitations"):
        if not isinstance(idea.get(k), list) or not idea[k]:
            return f"missing {k}"
    for k in ("alternatives", "rounds", "comparison", "sensitivities", "baseline"):
        if not all(isinstance(x, dict) for x in idea.get(k) or []):
            return f"every entry in {k} must be an object"
    if len(idea["alternatives"]) < 2 or not all(isinstance(a, dict) and a.get("id") for a in idea["alternatives"]):
        return "needs at least 2 alternatives, each with an id"
    if len(idea["rounds"]) < 2:
        return "needs at least 2 rounds"
    for r in idea["rounds"]:
        b = r.get("by_alternative")
        if not isinstance(b, list) or not b or not all(isinstance(x, dict) for x in b):
            return f"round {r.get('round')} needs by_alternative objects"
    return None
