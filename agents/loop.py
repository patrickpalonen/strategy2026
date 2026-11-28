"""One full agent iteration from your laptop: gen-agent -> ver-agent -> (coach-agent if approved).

    python -m agents.loop              # gen -> ver -> coach
    python -m agents.loop --skip-gen   # ver -> coach on the newest draft (e.g. after a verifier failure)

PAID: up to the three cycle caps (gen $0.30 + ver $0.75 + coach $0.30). Needs the `maritime` CLI
(logged in) and git access to the repo. It never merges anything: a merge needs a person's OK.

Each step is checked on GitHub before the next one starts:
  1. gen-agent runs; its new draft must be on branch agent/generator.
  2. ver-agent judges that draft; its verdict for THAT draft must be on branch agent/verifier.
     REJECTED -> the verdict commit on GitHub is the failure record; stop.
  3. APPROVED -> the judged draft must exist at the judged commit; coach-agent runs and opens a PR
     on branch agent/coach-<cycle>; the script prints the proposed prompt change.
The last line is `LOOP_RESULT: {json}` for Claude Code to read.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_URL = "https://github.com/patrickpalonen/strategy2026"
POLL_SECONDS = 20
TIMEOUT_SECONDS = {"gen-agent": 900, "ver-agent": 1500, "coach-agent": 900}


class LoopError(RuntimeError):
    pass


def log(msg: str):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def git(*args: str) -> str:
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if p.returncode != 0:
        raise LoopError(f"git {args[0]} failed: {p.stderr.strip()[:300]}")
    return p.stdout.strip()


def chat_once(agent: str, message: str) -> str | None:
    """One message, no retry. Returns the reply, or None if Maritime didn't answer."""
    try:
        p = subprocess.run(["maritime", "chat", agent, message, "--json"], cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        return json.loads(p.stdout)["response"]
    except (subprocess.TimeoutExpired, ValueError, KeyError, TypeError):
        return None


def status(agent: str, tries: int = 6) -> str:
    """'status' is free, so it is safe to retry (Maritime's API times out now and then)."""
    for _ in range(tries):
        reply = chat_once(agent, "status")
        if reply is not None:
            return reply
        time.sleep(10)
    raise LoopError(f"{agent} did not answer 'status' after {tries} tries (Maritime API down?)")


def start_cycle(agent: str) -> str:
    """Sends 'run one cycle' and returns the status from before it. A paid message is resent only
    when a status check proves the first one never arrived, so a timeout can't start two cycles."""
    before = status(agent)
    if "Busy" in before:
        raise LoopError(f"{agent} is already running a cycle. Wait for it, then try again.")
    for attempt in (1, 2):
        reply = chat_once(agent, "run one cycle")
        if reply and ("Cycle started" in reply or "already running" in reply):
            log(f"{agent}: cycle started")
            return before
        time.sleep(10)
        now = status(agent)
        if "Busy" in now or now != before:
            log(f"{agent}: cycle started (confirmed by status)")
            return before
        log(f"{agent}: 'run one cycle' did not arrive (attempt {attempt})")
    raise LoopError(f"Could not start a cycle on {agent}.")


def wait_done(agent: str, before: str) -> str:
    """Polls the free status until the cycle is over. Returns the agent's 'Last result' text."""
    deadline, seen_busy = time.time() + TIMEOUT_SECONDS[agent], False
    while time.time() < deadline:
        time.sleep(POLL_SECONDS)
        try:
            now = status(agent, tries=2)
        except LoopError:
            continue
        seen_busy = seen_busy or "Busy" in now
        if "Busy" not in now and (now != before or seen_busy):
            return now.split("Last result:", 1)[-1].strip()
    raise LoopError(f"{agent} did not finish within {TIMEOUT_SECONDS[agent] // 60} minutes.")


def fetch(branch: str) -> str | None:
    """Fetches one agent branch; returns its commit, or None if it doesn't exist."""
    if not git("ls-remote", "--heads", "origin", branch):
        return None
    git("fetch", "--quiet", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")
    return git("rev-parse", f"origin/{branch}")


def exists(ref: str, path: str) -> bool:
    try:
        git("cat-file", "-e", f"{ref}:{path}")
        return True
    except LoopError:
        return False


def json_block(text: str) -> dict | None:
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    return json.loads(m.group(1)) if m else None


def newest_draft() -> str | None:
    if not fetch("agent/generator"):
        return None
    drafts = sorted(p for p in git("ls-tree", "--name-only", "origin/agent/generator", "drafts/").splitlines()
                    if re.match(r"drafts/agent-.*\.md$", p))
    return drafts[-1] if drafts else None


def run(skip_gen: bool = False) -> dict:
    out = {"stage": "generator"}

    # 1. Generator (or, with --skip-gen, the newest existing draft)
    if skip_gen:
        draft = newest_draft()
        if not draft:
            return {**out, "status": "GENERATOR_FAILED", "detail": "no draft on agent/generator"}
        log(f"Skipping gen-agent; verifying the newest draft {draft}")
    else:
        before = start_cycle("gen-agent")
        gen_result = wait_done("gen-agent", before)
        log(f"gen-agent: {gen_result}")
        m = re.search(r"Draft (drafts/agent-\S+\.md) pushed", gen_result)
        if not m:
            return {**out, "status": "GENERATOR_FAILED", "detail": gen_result}
        draft = m.group(1)
    gen_sha = fetch("agent/generator")
    if not gen_sha or not exists(gen_sha, draft):
        return {**out, "status": "GENERATOR_FAILED", "detail": f"{draft} is not on agent/generator"}
    out.update(draft=draft, draft_url=f"{REPO_URL}/blob/{gen_sha}/{draft}")
    log(f"Draft found on GitHub: {out['draft_url']}")

    # 2. Verifier
    out["stage"] = "verifier"
    before = start_cycle("ver-agent")
    ver_result = wait_done("ver-agent", before)
    log(f"ver-agent: {ver_result}")
    ver_sha = fetch("agent/verifier")
    result = json_block(git("show", f"{ver_sha}:draft-results/draft-results.md")) if ver_sha else None
    if not result or result.get("draft_path") != draft:
        return {**out, "status": "VERIFIER_FAILED", "detail": ver_result}
    out.update(verdict=result["status"], passed=result.get("passed"), judged=result.get("judged"),
               min_pass=result.get("min_pass"), problems=result.get("problems", []),
               criteria={r["id"]: f"{r['passes']}/{r['runs']}" for r in result["criteria"]},
               verdict_url=f"{REPO_URL}/blob/{ver_sha}/draft-results/draft-results.md")
    if result["status"] != "APPROVED":
        log(f"Draft FAILED verification. Failure record on GitHub: {out['verdict_url']}")
        return {**out, "status": "REJECTED"}

    # 3. Coach
    out["stage"] = "coach"
    if not exists(result["draft_commit"], draft):
        return {**out, "status": "COACH_SKIPPED", "detail": "approved draft not found at the judged commit"}
    before = start_cycle("coach-agent")
    coach_result = wait_done("coach-agent", before)
    log(f"coach-agent: {coach_result}")
    branch = f"agent/coach-{result['cycle']}"
    coach_sha = fetch(branch)
    if not coach_sha:
        return {**out, "status": "COACH_FAILED", "detail": coach_result}
    git("fetch", "--quiet", "origin", "main")
    pr = re.search(r"https://github\.com/\S+/pull/\d+", coach_result)
    out.update(status="PROMOTION_PROPOSED", coach_branch=branch, pr_url=pr.group(0) if pr else None,
               prompt_diff=git("diff", f"origin/main...origin/{branch}", "--", "agents/generator/prompt.md"),
               version_entry=git("show", f"origin/{branch}:versions/README.md").split("## ", 2)[1][:1500])
    return out


def main():
    try:
        out = run(skip_gen="--skip-gen" in sys.argv)
    except LoopError as e:
        out = {"status": "ERROR", "detail": str(e)}
    for k in ("prompt_diff", "version_entry"):
        if out.get(k):
            print(f"\n--- {k} ---\n{out[k]}")
    print("\nLOOP_RESULT: " + json.dumps({k: v for k, v in out.items() if k not in ("prompt_diff", "version_entry")}))
    sys.exit(0 if out["status"] in ("REJECTED", "PROMOTION_PROPOSED") else 1)


if __name__ == "__main__":
    main()
