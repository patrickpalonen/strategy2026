"""Strategic Response Simulation orchestrator: five rounds, six agents on six Maritime VMs, one authoritative state.

    python -m agents.sim start "Vireon introduces a 12% surcharge ..." [--objective ...] [--surprise] [--mock]
    python -m agents.sim run <sim_id>            # runs the NEXT round (needs the previous round approved)
    python -m agents.sim approve <sim_id> [--action "..."] [--note "..."] [--assume key=low|base|high]
    python -m agents.sim stop <sim_id> [--note "..."]
    python -m agents.sim compare <sim_id>        # COMP-AGENT, after round 5 and an approval
    python -m agents.sim status <sim_id>
    python -m agents.sim auto "<action>" [--max-cost 15]   # agent-run: all 5 rounds + COMP, no gates
    python -m agents.sim auto <sim_id>                     # resume an agent-run that stopped

Each round: RES -> UPDATER -> (Python transition) -> GEN -> VER -> [one bounded correction] -> COACH -> SAVE.
Every stage output is saved the moment it arrives (checkpoint), so `run` resumes without paying twice.
Completed rounds are never rewritten; human decisions are appended to decisions.jsonl.
PAID in Maritime mode (see the estimate `start` and `run` print). --mock runs every stage locally for free.
"""
import argparse
import datetime as dt
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from agents import common as c
from agents import records, srs
from core import srs_world as sw
from core import vireon

ROOT = Path(__file__).resolve().parents[1]
SIM_DIR = ROOT / "simulation_rounds"
OUT_DIR = ROOT / "outputs"
STAGES = ["res", "updater", "gen", "ver", "coach"]
AGENT = {"res": "res-agent", "updater": "updater-agent", "gen": "gen-agent", "ver": "ver-agent",
         "coach": "coach-agent", "comp": "comp-agent"}
# Per-VM settings (mirrors each VM's env; used for the cost estimate only).
MAX_TOKENS = {"res": 10000, "updater": 10000, "gen": 20000, "ver": 12000, "coach": 12000, "comp": 15000}
CYCLE_CAP = {"res": 0.35, "updater": 0.35, "gen": 0.45, "ver": 0.90, "coach": 0.30, "comp": 0.50}
PRICE_IN, PRICE_OUT = 4.0, 20.0  # OpenRouter Opus 5.5, USD per 1M tokens
FILES = {"res": "stakeholder_responses.json", "updater": "world_state_update.json", "gen": "company_response.json",
         "ver": "verification_report.json", "coach": "coach_assessment.json"}
OBJECTIVE = ("Protect Vireon's three-year margin and strategic position in the touched businesses "
             "(US separators, pumps and service; Southeast Asia) while testing the action. [ASSUMPTION: default objective]")
CONSTRAINTS = [
    "Brno gives at most ~520 h/week; the tripwire is 400 h/week for US orders (brno_assembly_hours_weekly.csv, decisions.csv)",
    "2027 spearhead budget is EUR 6M (spearhead_budget.csv)",
    "The 2027 incentive plan changes only at the start of a fiscal year (incentive_plan_2027.csv)",
    "Separator and pump tariffs are separate (tariff_schedule.csv)",
    "Harbor Ridge takes a 23% commission on US revenue (harbor_ridge_monthly.csv)",
]


class SimError(RuntimeError):
    pass


# ── Run lock: one orchestrator per simulation at a time ───────────────────────────────────────
# A clean run takes the lock and always releases it (finally), so a normal run never notices it. A second run
# of the same simulation is refused before it sends anything. A lock left by a crashed or killed run is stale
# (its process is gone, or it's older than LOCK_STALE_HOURS) and is cleared automatically on the next run.
LOCK_STALE_HOURS = 12
_held: dict[str, int] = {}  # sim ids this process holds (re-entrant: auto -> run_round -> compare)


def lock_path(sim_id: str) -> Path:
    return SIM_DIR.parent / "data" / "cache" / "srs-locks" / f"{sim_id}.lock"  # gitignored, never committed


def _alive(pid: int) -> bool:
    if pid == os.getpid():
        return True
    if os.name == "nt":  # os.kill(pid, 0) would terminate the process on Windows, so ask the OS instead
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def lock_holder(sim_id: str) -> dict | None:
    """The live holder of the lock, or None if there's no lock or it is stale."""
    p = lock_path(sim_id)
    try:
        h = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError):  # half-written by a run starting this instant, or corrupt
        return {"pid": None, "note": "unreadable lock"} if time.time() - p.stat().st_mtime < 60 else None
    try:
        age_h = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(h["started"])).total_seconds() / 3600
    except (KeyError, ValueError, TypeError):
        age_h = LOCK_STALE_HOURS + 1
    if age_h > LOCK_STALE_HOURS:
        return None
    if h.get("host") == socket.gethostname() and not _alive(int(h.get("pid", 0))):
        return None
    return h


@contextmanager
def run_lock(sim_id: str):
    if _held.get(sim_id):
        _held[sim_id] += 1
        try:
            yield
        finally:
            _held[sim_id] -= 1
        return
    p = lock_path(sim_id)
    p.parent.mkdir(parents=True, exist_ok=True)
    me = {"pid": os.getpid(), "host": socket.gethostname(), "started": now(), "command": " ".join(sys.argv[1:])[:200]}
    for _ in range(2):
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            holder = lock_holder(sim_id)
            if holder:
                raise SimError(f"{sim_id} is already running in another process (pid {holder.get('pid')}, "
                               f"since {holder.get('started', '?')}). Nothing was sent. Wait for it to finish; if that "
                               f"process is gone, run `python -m agents.sim unlock {sim_id}`.")
            log(f"Clearing a stale run lock on {sim_id} (its process is gone).")
            p.unlink(missing_ok=True)
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(me, f)
        break
    else:
        raise SimError(f"Could not take the run lock for {sim_id}.")
    _held[sim_id] = 1
    try:
        yield
    finally:
        _held.pop(sim_id, None)
        try:
            h = json.loads(p.read_text(encoding="utf-8"))
            if h.get("pid") == me["pid"] and h.get("host") == me["host"]:
                p.unlink(missing_ok=True)
        except (OSError, ValueError):
            pass
        share(sim_id)


def share(sim_id: str):
    """Push this run's records to GitHub (branch srs-records) so every UI can show it. Never raises."""
    if SIM_DIR == ROOT / "simulation_rounds":  # not for tests or other temporary folders
        msg = records.publish_quietly(sim_id)
        if msg:
            log(msg)


def unlock(sim_id: str, force: bool = False) -> str:
    holder = lock_holder(sim_id)
    if holder and not force:
        raise SimError(f"{sim_id} is held by a live process (pid {holder.get('pid')}); use --force only if you are sure.")
    lock_path(sim_id).unlink(missing_ok=True)
    return f"Run lock on {sim_id} cleared."


def log(msg: str):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


# ── Files: write-once records ─────────────────────────────────────────────────────────────

def sim_path(sim_id: str) -> Path:
    if not re.fullmatch(r"srs-[0-9TZ]+(-[a-z0-9]+)*", sim_id):
        raise SimError(f"bad simulation id {sim_id!r}")
    return SIM_DIR / sim_id


def rdir(sim_id: str, n: int) -> Path:
    return sim_path(sim_id) / f"round_{n:02d}"


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def write_new(path: Path, data, keep_old: bool = False):
    """Write-once. keep_old=True moves an earlier attempt aside (only inside an unfinished round)."""
    if path.exists():
        if not keep_old:
            raise SimError(f"refusing to overwrite {path.as_posix().removeprefix(ROOT.as_posix() + '/')}")
        n = 1
        while path.with_suffix(f".attempt{n}{path.suffix}").exists():
            n += 1
        path.rename(path.with_suffix(f".attempt{n}{path.suffix}"))
    path.parent.mkdir(parents=True, exist_ok=True)
    text = data if isinstance(data, str) else json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def save_manifest(sim_id: str, m: dict):
    m["updated"] = now()
    (sim_path(sim_id) / "manifest.json").write_text(json.dumps(m, indent=1) + "\n", encoding="utf-8")


def decisions(sim_id: str) -> list[dict]:
    p = sim_path(sim_id) / "decisions.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def add_decision(sim_id: str, event: dict):
    event = {"at": now(), **event}
    with open(sim_path(sim_id) / "decisions.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event


# ── Transports: where a stage runs ──────────────────────────────────────────────────────────

class LocalMock:
    """Runs a stage in-process with mock LLM replies (free). For offline tests and rehearsal."""

    def __init__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="srs-mock-"))

    def run(self, stage: str, job: dict) -> dict:
        c.MOCK, c.DATA_DIR = True, self.tmp
        return srs.run_job(job, check_role=False)


class Maritime:
    """Upload the job to the stage's VM, start it over chat, poll the free status, download the output."""
    POLL, TIMEOUT = 15, 1200

    def __init__(self):
        self.ids = {}

    def cli(self, *args: str, timeout: int = 120) -> str:
        for attempt in range(4):  # the Maritime API times out now and then; every call here is safe to repeat
            try:
                p = subprocess.run(["maritime", *args], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
                if p.returncode == 0:
                    return p.stdout
                err = p.stderr.strip()[:300]
            except subprocess.TimeoutExpired:
                err = "timeout"
            time.sleep(5 * (attempt + 1))
        raise SimError(f"maritime {args[0]} {args[1] if len(args) > 1 else ''} failed: {err}")

    def agent_id(self, name: str) -> str:
        if not self.ids:
            rows = json.loads(self.cli("agents", "list", "--json"))
            self.ids = {a["name"]: a["id"] for a in (rows.get("results", rows) if isinstance(rows, dict) else rows)}
        if name not in self.ids:
            raise SimError(f"Maritime agent {name} does not exist")
        return self.ids[name]

    def chat(self, name: str, message: str) -> str:
        return json.loads(self.cli("chat", name, message, "--json"))["response"]

    def run(self, stage: str, job: dict) -> dict:
        name = AGENT[stage]
        aid = self.agent_id(name)
        job_id = job["job_id"]
        status = self.chat(name, f"srs-status {job_id}")  # also wakes a sleeping VM
        if "SRS done" not in status and "SRS running" not in status:
            tmp = Path(tempfile.mkdtemp(prefix="srs-job-")) / f"{job_id}.json"
            tmp.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
            self.cli("files", "upload", aid, str(tmp), "--dest-dir", "/data/srs/jobs")
            reply = self.chat(name, f"srs {job_id}")
            if "SRS busy" in reply:
                raise SimError(f"{name} is busy with another cycle or job; try again later")
            log(f"{name}: {reply}")
        deadline = time.time() + self.TIMEOUT
        while time.time() < deadline:
            status = self.chat(name, f"srs-status {job_id}")
            if "SRS done" in status:
                return json.loads(self.cli("files", "download", aid, "--path", f"/data/srs/out/{job_id}.json"))
            if "SRS error" in status or "SRS unknown" in status:
                raise SimError(f"{name}: {status}")
            time.sleep(self.POLL)
        raise SimError(f"{name} did not finish {job_id} within {self.TIMEOUT // 60} minutes")


def transport_for(cfg: dict):
    return LocalMock() if cfg["mode"] == "mock" else Maritime()


# ── Context for the agents ──────────────────────────────────────────────────────────────────

def case_context() -> str:
    task = (ROOT / "agents/generator/task.md").read_text(encoding="utf-8")
    keep = [s for s in re.split(r"(?m)^(?=## )", task) if s.startswith(("## Reference figures", "## Competitors in the data"))]
    return vireon.fact_sheet() + "\n\n" + "".join(keep).strip()


def actors() -> list[dict]:
    return [{k: a[k] for k in ("id", "name", "side", "brief", "params", "evidence")} for a in sw.cfg()["actors"]]


def history(sim_id: str, upto: int) -> list[dict]:
    """Compact causal history of the completed rounds before `upto` (full detail for the last two)."""
    out = []
    for n in range(1, upto):
        d = rdir(sim_id, n)
        res, upd, gen, ver, coach = (read(d / FILES[s]) for s in STAGES)
        act = read(d / "action.json") or {}
        row = {"round": n, "action": act.get("text"), "verdict": (ver or {}).get("output", {}).get("verdict"),
               "next_action": (coach or {}).get("output", {}).get("refined_response", {}).get("action")}
        if n >= upto - 2:
            row["reactions"] = [f"{x.get('id')} {x.get('actor')}: {x.get('reaction')}"
                                for x in (res or {}).get("output", {}).get("reactions", [])]
            row["applied"] = [f"{x['id']} {x.get('param')} {x.get('shift')}" for x in (upd or {}).get("transition", {}).get("applied", [])]
            row["deferred"] = [f"{x['id']} {x.get('param')} -> round {x.get('effective_round')}"
                               for x in (upd or {}).get("transition", {}).get("deferred", [])]
            row["metric_changes"] = [f"{x['label']}: {x['before']} -> {x['after']} {x['unit']}"
                                     for x in (upd or {}).get("transition", {}).get("metric_changes", [])]
            v = (ver or {}).get("output", {})  # carried forward so the next round resolves them
            row["open_verifier_conditions"] = list(v.get("conditions", [])) + [
                f"[{f.get('severity')}] {f.get('agent')}: {f.get('issue')}" for f in v.get("findings", [])
                if isinstance(f, dict) and f.get("severity") in ("critical", "major")]
        out.append(row)
    return out


def payload(stage: str, cfg: dict, n: int, action: dict, start: dict, saved: dict, provisional: dict | None) -> dict:
    sim_id = cfg["simulation_id"]
    p = {"objective": cfg["objective"], "round": n, "of_rounds": sw.ROUNDS, "period": start["period"],
         "action": action, "constraints": cfg["constraints"], "history": history(sim_id, n)}
    if stage == "res":
        p.update(world=sw.brief(start), actors=actors(), case_context=case_context())
    elif stage == "updater":
        p.update(world=sw.brief(start), stakeholder_responses=saved["res"],
                 action_has_approved_shifts=bool(action.get("param_shifts")),
                 company_levers=sw.cfg()["company_levers"],
                 actor_params={a["id"]: a["params"] for a in sw.cfg()["actors"]}, case_context=case_context())
    elif stage == "gen":  # compact views: gen-agent's job cap ($0.45 at 20k output tokens) leaves ~35k characters of input
        tr, upd = saved["transition"], saved["updater"]
        p.update(world=sw.brief(provisional, compact=True), company_levers=sw.cfg()["company_levers"],
                 stakeholder_responses=[{k: x.get(k) for k in ("id", "actor", "reaction", "motivation", "effective_round",
                                                                "interactions")} for x in saved["res"]["reactions"]],
                 transition={"metric_changes": tr["metric_changes"], "flags": tr["flags"],
                             "broken_assumptions": tr["broken_assumptions"],
                             "applied": [f"{x['id']} ({x.get('source')}) {x.get('param')} {x.get('shift')}" for x in tr["applied"]],
                             "deferred": [f"{x['id']} ({x.get('source')}) {x.get('param')} -> round {x.get('effective_round')}"
                                          for x in tr["deferred"]]},
                 updater={k: upd.get(k) for k in ("strategic_position", "qualitative_changes", "risks", "opportunities")},
                 reasoning_guidance=(ROOT / c.PROMPT_PATH).read_text(encoding="utf-8"), case_context=vireon.fact_sheet())
    elif stage == "ver":
        p.update(world_before=sw.brief(start), world=sw.brief(provisional), stakeholder_responses=saved["res"],
                 updater=saved["updater"], transition=saved["transition"], company_response=saved["gen"],
                 case_context=case_context())
    elif stage == "coach":
        p.update(world=sw.brief(provisional, compact=True), transition={k: saved["transition"][k] for k in ("metric_changes", "deferred", "flags")},
                 company_response=saved["gen"], verification=saved["ver"], company_levers=sw.cfg()["company_levers"])
    return p


STANDARDS_MARGIN = 3000  # ver-agent adds its answer key on the VM; the orchestrator never sees it


def job_cost(job: dict, payload: dict, compact_json: bool) -> float:
    """The same worst-case estimate the VM checks before its call (agents/common.Budget.estimate)."""
    chars = len(c.compact_text(srs.instructions(job["stage"]))) + len(c.compact_text(srs.build_prompt(job, payload, compact_json)))
    chars += STANDARDS_MARGIN if job["stage"] == "ver" else 0
    return (chars / 3 * PRICE_IN + MAX_TOKENS[job["stage"]] * PRICE_OUT) / 1e6


def fit(job: dict):
    """The general compaction rule, applied before upload: the first variant that fits the VM's per-call cap is
    sent (original, lossless JSON compaction, then srs.compact_levels, which keeps pivotal data). The VM applies
    the same rule again, so a job is never refused for size if any compaction fits."""
    cap = CYCLE_CAP[job["stage"]] - 0.002
    if job_cost(job, job["payload"], False) <= cap:
        job["input_compaction"] = []
        return
    steps = ["JSON whitespace removed"]
    if job_cost(job, job["payload"], True) <= cap:
        job["input_compaction"] = steps
        return
    for name, p in srs.compact_levels(job["payload"]):
        steps.append(name)
        if job_cost(job, p, True) <= cap:
            job["payload"], job["input_compaction"] = p, steps
            log(f"{job['stage']}: input compacted to fit ${CYCLE_CAP[job['stage']]:.2f}: {'; '.join(steps)}")
            return
    raise SimError(f"{job['stage']} input exceeds its ${CYCLE_CAP[job['stage']]:.2f} cap even after every compaction step "
                   f"(~${job_cost(job, p, True):.3f}); nothing was sent")


def estimate(stage: str, chars: int) -> float:
    return min(CYCLE_CAP[stage], ((chars + 6000) / 3 * PRICE_IN + MAX_TOKENS[stage] * PRICE_OUT) / 1e6)


def round_estimate() -> str:
    worst = sum(CYCLE_CAP[s] for s in STAGES)
    typical = sum(estimate(s, 30000) for s in STAGES) * 0.6
    return f"about ${typical:.2f} typical, at most ${worst:.2f} (cycle caps), plus up to one correction"


# ── Commands ────────────────────────────────────────────────────────────────────────────────

def start(action: str, objective: str | None = None, surprise: bool = False, mock: bool = False) -> str:
    action = action.strip()
    if len(action) < 10:
        raise SimError("Describe the strategic action in a sentence (who does what, and why).")
    sim_id = "srs-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ("-mock" if mock else "")
    base, i = sim_id, 2
    while sim_path(sim_id).exists():  # two starts in the same second
        sim_id, i = f"{base}-{i}", i + 1
    d = sim_path(sim_id)
    data_version = subprocess.run(["git", "log", "-1", "--format=%H", "--", "data/vireon"], cwd=ROOT,
                                  capture_output=True, text=True).stdout.strip()
    cfg = {"simulation_id": sim_id, "created": now(), "mode": "mock" if mock else "maritime",
           "initial_action": action, "objective": (objective or OBJECTIVE).strip(), "constraints": CONSTRAINTS,
           "assumptions": {"behavioural": "Stakeholder responses are simulated hypotheses, not predictions.",
                           "engine": "Euro figures come only from core/engine.py on data/vireon/srs_config.json.",
                           "spearhead": "No spearhead spend is committed unless an approved action says so."},
           "surprise_events": surprise, "rounds": sw.ROUNDS, "periods": sw.PERIODS, "company": "vireon",
           "source_data_version": data_version or "uncommitted",
           "agents": {s: {"vm": AGENT[s], "max_tokens": MAX_TOKENS[s], "cycle_cap_usd": CYCLE_CAP[s]} for s in AGENT}}
    write_new(d / "simulation_config.json", cfg)
    write_new(d / "initial_world_state.json", sw.initial_world(sim_id))
    save_manifest(sim_id, {"simulation_id": sim_id, "status": "ready", "current_round": 1, "rounds": {},
                           "cost_usd": 0.0, "next_action": {"text": action, "param_shifts": {}, "source": "user"}})
    return (f"Simulation {sim_id} initialised ({cfg['mode']} mode). Round 1 of {sw.ROUNDS}.\n"
            f"Action: {action}\nObjective: {cfg['objective']}\n"
            f"Estimated API cost per round: {round_estimate()}." + (" Mock mode: free." if mock else ""))


def _stage(t, cfg, n, stage, action, start_w, saved, provisional, m, attempt=1, corrections=None):
    sim_id = cfg["simulation_id"]
    job = {"job_id": f"{sim_id}-r{n}-{stage}-a{attempt}", "simulation_id": sim_id, "round": n, "stage": stage,
           "payload": payload(stage, cfg, n, action, start_w, saved, provisional), "corrections": corrections}
    fit(job)
    log(f"Round {n}: {stage} ({AGENT[stage]}){' correction' if corrections else ''}")
    res = t.run(stage, job)
    out = res["output"]
    problem = sw.validate(stage, out, sim_id, n)
    if problem:
        raise SimError(f"Round {n} {stage} output rejected: {problem}")
    m["cost_usd"] = round(m["cost_usd"] + float(res.get("cost_usd", 0)), 4)
    meta = {k: res.get(k) for k in ("job_id", "model", "effort", "max_tokens", "cost_usd", "mock", "input_compaction")}
    meta["orchestrator_compaction"] = job.get("input_compaction", [])
    return out, meta


def run_round(sim_id: str, accept_failed: bool = False, transport=None) -> str:
    sim_path(sim_id)  # validates the id before it is used in a file name
    with run_lock(sim_id):
        return _run_round(sim_id, accept_failed, transport)


def _run_round(sim_id: str, accept_failed: bool = False, transport=None) -> str:
    d = sim_path(sim_id)
    cfg, m = read(d / "simulation_config.json"), read(d / "manifest.json")
    if not cfg:
        raise SimError(f"{sim_id} not found")
    if m["status"] in ("stopped", "complete", "compared"):
        raise SimError(f"{sim_id} is {m['status']}")
    n = m["current_round"]
    if n > sw.ROUNDS:
        raise SimError("All five rounds are done. Approve and run `compare`.")
    if str(n) in m["rounds"] and m["rounds"][str(n)].get("status") == "complete":
        raise SimError(f"Round {n} is already complete")
    if m["status"] == "awaiting_approval":
        raise SimError(f"Round {n - 1} needs approval first: python -m agents.sim approve {sim_id}")
    if m["status"] == "needs_human" and not accept_failed:
        raise SimError("The verifier failed this round twice. Review it, then `run --accept-failed` or `stop`.")
    t = transport or transport_for(cfg)
    rd = rdir(sim_id, n)

    # Round start: the accepted world from the previous round, and the approved action. Never a reset.
    action = read(rd / "action.json") or m["next_action"]
    if n == 1:
        start_w = read(d / "initial_world_state.json")
    else:
        prev = read(rdir(sim_id, n - 1) / "final_world_state.json")
        if prev is None:
            raise SimError(f"Round {n - 1} has no accepted world state")
        start_w = read(rd / "initial_world_state.json") or sw.advance(prev)
        changes = m.get("assumption_changes", {})
        if changes and not (rd / "initial_world_state.json").exists():
            start_w["assumptions"].update(changes)
            start_w["metrics"] = sw.metrics(start_w)
    if not (rd / "action.json").exists():
        write_new(rd / "action.json", action)
        write_new(rd / "initial_world_state.json", start_w)
        write_new(rd / "strategic_action.md", f"# Round {n}: strategic action tested\n\n{action.get('text')}\n\n"
                  f"- Source: {action.get('source')}\n- Approved lever shifts: {json.dumps(action.get('param_shifts') or {})}\n")
    m.update(status="running")
    m["rounds"].setdefault(str(n), {"status": "running", "started": now()})
    save_manifest(sim_id, m)
    event = (sw.cfg()["rounds"][n - 1].get("event") if cfg["surprise_events"] and n <= len(sw.cfg()["rounds"]) else None)

    def load(stage):
        x = read(rd / FILES[stage])
        return x["output"] if x and stage != "updater" else (x["updater"] if x else None)

    saved = {s: load(s) for s in STAGES}
    provisional = None

    def do(stage, attempt=1, corrections=None):
        nonlocal provisional
        out, meta = _stage(t, cfg, n, stage, action, start_w, saved, provisional, m, attempt, corrections)
        saved[stage] = out
        if stage == "updater":
            provisional, tr = sw.apply_transition(start_w, action, saved["res"], out, event)
            saved["transition"] = tr
            write_new(rd / FILES[stage], {"meta": meta, "updater": out, "transition": tr, "provisional_world": provisional},
                      keep_old=attempt > 1)
        else:
            write_new(rd / FILES[stage], {"meta": meta, "output": out}, keep_old=attempt > 1)
        save_manifest(sim_id, m)

    try:
        if saved["res"] is None:
            do("res")
        if saved["updater"] is None:
            do("updater")
        else:
            x = read(rd / FILES["updater"])
            provisional, saved["transition"] = x["provisional_world"], x["transition"]
        if saved["gen"] is None:
            do("gen")
        if saved["ver"] is None:
            do("ver")
        # One bounded correction: redo the earliest failing stage and everything downstream, then re-verify.
        ver = saved["ver"]
        material = [f for f in ver.get("findings", []) if isinstance(f, dict) and f.get("severity") in ("critical", "major")]
        if ver["verdict"] == "FAIL" and not (rd / FILES["ver"]).with_suffix(".attempt1.json").exists() and not accept_failed:
            agents_hit = {f.get("agent") for f in material} or {"gen"}
            first = next(s for s in ("res", "updater", "gen") if s in agents_hit or s == "gen")
            for s in STAGES[STAGES.index(first):4]:
                do(s, attempt=2, corrections=[f for f in material if f.get("agent") == s] or None)
            ver = saved["ver"]
        if ver["verdict"] == "FAIL" and not accept_failed:
            m["status"] = "needs_human"
            save_manifest(sim_id, m)
            return (f"PAUSED: the verifier failed round {n} after one correction.\n"
                    + "\n".join(f"- [{f.get('severity')}] {f.get('agent')}: {f.get('issue')}" for f in ver.get("findings", []))
                    + f"\nReview {rd.as_posix().removeprefix(ROOT.as_posix() + '/')}, then `run {sim_id} --accept-failed` or `stop {sim_id}`.")
        if ver["verdict"] == "FAIL":
            add_decision(sim_id, {"type": "accept_failed_verification", "round": n})
        if saved["coach"] is None:
            do("coach")
    except (SimError, c.BudgetExceeded) as e:
        m["status"] = "interrupted"
        m["rounds"][str(n)]["error"] = str(e)
        save_manifest(sim_id, m)
        return f"INTERRUPTED in round {n}: {e}\nFix the cause and run again; finished stages are not repeated."

    # SAVE: the provisional world becomes the accepted world for this round.
    if provisional is None:
        provisional = read(rd / FILES["updater"])["provisional_world"]
    write_new(rd / "final_world_state.json", provisional)
    nxt = _next_action(saved["coach"], n)
    m["rounds"][str(n)] = {"status": "complete", "finished": now(), "verdict": saved["ver"]["verdict"]}
    m.update(status="awaiting_approval" if n < sw.ROUNDS else "awaiting_compare_approval",
             current_round=n + 1, next_action=nxt)
    summary = round_summary(sim_id, n)
    write_new(rd / "round_summary.md", summary)
    save_manifest(sim_id, m)
    q = (f"Round {n} of 5 is complete. Do you approve proceeding to Round {n + 1} using the recommended company "
         f"response and latest verified world state?" if n < sw.ROUNDS else
         "Round 5 of 5 is complete. Do you approve running COMP-AGENT on the full five-round trajectory?")
    return summary + f"\n\nEstimated API cost of the next step: {round_estimate() if n < sw.ROUNDS else 'at most $0.50'}.\n\n{q}"


def _next_action(coach: dict, n: int) -> dict:
    """COACH's refined response, limited to company levers. Becomes A(r+1) only after human approval."""
    rr = coach["refined_response"]
    levers, shifts, dropped = sw.cfg()["company_levers"], {}, []
    for k, v in (rr.get("param_shifts") or {}).items():
        (shifts.__setitem__(k, v) if k in levers else dropped.append(k))
    return {"text": rr["action"], "param_shifts": shifts, "source": f"coach round {n}", "dropped_shifts": dropped,
            "rationale": rr.get("rationale", "")}


def round_summary(sim_id: str, n: int) -> str:
    rd = rdir(sim_id, n)
    init = read(sim_path(sim_id) / "initial_world_state.json")
    act, final = read(rd / "action.json"), read(rd / "final_world_state.json")
    res, upd, gen, ver, coach = (read(rd / FILES[s]) for s in STAGES)
    tr = upd["transition"]
    first = {x["key"]: x for x in init["metrics"]}
    keys = ("value_3y", "annual_margin", "us_margin", "open_orders_margin_pct", "orders_at_risk", "us_volume_change_pct",
            "us_renewal_rate_pct", "brno_us_hours_weekly")
    cum = [f"| {x['label']} | {first[x['key']]['value']} | {x['value']} | {x['value'] - first[x['key']]['value']:+.2f} | {x['unit']} |"
           for x in final["metrics"] if x["key"] in keys]
    v = ver["output"]
    lines = [
        f"**Round {n} of {sw.ROUNDS}** ({final['period']}) · `{sim_id}`", "",
        f"**Strategic action tested:** {act['text']}", "",
        "**Most significant stakeholder responses**", "",
        *[f"- **{x.get('actor')}** ({x.get('id')}, lands round {x.get('effective_round')}): {x.get('reaction')}"
          for x in res["output"]["reactions"]], "",
        "**Changes to the world state (engine-calculated)**", "",
        *[f"- {x['label']}: {x['before']} -> {x['after']} {x['unit']} ({x['change']:+})" for x in tr["metric_changes"]], "",
        f"Applied: {', '.join(x['id'] for x in tr['applied']) or 'none'}. "
        f"Rejected by Python checks: {len(tr['rejected'])}" + (f" ({'; '.join(x['id'] + ': ' + x['reason'] for x in tr['rejected'])})" if tr["rejected"] else ""), "",
        "**Cumulative since round 1**", "", "| Metric | Start | Now | Change | Unit |", "|---|---|---|---|---|", *cum, "",
        f"**Company response (GEN)**\n\n{gen['output']['proposed_response']['action']}", "",
        f"**Verification: {v['verdict']}**", "",
        *[f"- [{f.get('severity')}] {f.get('agent')}: {f.get('issue')}" for f in v.get("findings", [])],
        *[f"- Condition: {x}" for x in v.get("conditions", [])], "",
        f"**Coach**\n\n{coach['output']['leadership_summary']}", "",
        "**Risks and assumptions still open**", "",
        *[f"- {x}" for x in (coach['output'].get('risks', []) + coach['output'].get('uncertainties', []))[:6]],
        *[f"- Tripwire: {x}" for x in tr["flags"]], "",
        "**Pending consequences**", "",
        *([f"- {p['id']} ({p.get('source')}): {p['param']} {p['shift']} in round {p['effective_round']}" for p in final["pending"]] or ["- none"]), "",
        f"**Proposed next strategic action**\n\n{coach['output']['refined_response']['action']}",
    ]
    return "\n".join(lines) + "\n"


def approve(sim_id: str, action: str | None = None, note: str = "", assume: list[str] | None = None,
            by: str = "human") -> str:
    out = _approve(sim_id, action, note, assume, by)
    if not _held.get(sim_id):  # inside an agent-run, the run shares everything when it ends
        share(sim_id)
    return out


def _approve(sim_id: str, action: str | None = None, note: str = "", assume: list[str] | None = None,
             by: str = "human") -> str:
    m = read(sim_path(sim_id) / "manifest.json")
    if m["status"] == "awaiting_compare_approval":
        add_decision(sim_id, {"type": "approve_compare", "round": sw.ROUNDS, "note": note, "approved_by": by})
        m["status"] = "complete"
        save_manifest(sim_id, m)
        return "Approved: COMP-AGENT may run. Next: python -m agents.sim compare " + sim_id
    if m["status"] != "awaiting_approval":
        raise SimError(f"Nothing to approve (status {m['status']}).")
    n = m["current_round"] - 1
    nxt = dict(m["next_action"])
    if action and action.strip() != nxt["text"]:
        # A human edit replaces the coach's quantification; UPDATER quantifies it next round and VER checks it.
        nxt = {"text": action.strip(), "param_shifts": {}, "source": f"human modification of coach round {n}",
               "original": m["next_action"]}
    changes = {}
    spec = sw.cfg()["assumptions"]
    for a in assume or []:
        k, _, v = a.partition("=")
        if k not in spec or v not in ("low", "base", "high"):
            raise SimError(f"--assume must be key=low|base|high with key in {sorted(spec)}")
        changes[k] = v
    add_decision(sim_id, {"type": "approve", "round": n, "next_round": n + 1, "action": nxt, "approved_by": by,
                          "modified": nxt.get("source", "").startswith("human"), "assumption_changes": changes, "note": note})
    m.update(status="ready", next_action=nxt)
    m.setdefault("assumption_changes", {}).update(changes)
    save_manifest(sim_id, m)
    return f"Round {n + 1} approved with action: {nxt['text']}"


def stop(sim_id: str, note: str = "") -> str:
    m = read(sim_path(sim_id) / "manifest.json")
    add_decision(sim_id, {"type": "stop", "round": m["current_round"], "note": note})
    m["status"] = "stopped"
    save_manifest(sim_id, m)
    if not _held.get(sim_id):
        share(sim_id)
    return f"{sim_id} stopped. Its records stay in simulation_rounds/{sim_id}."


def compare(sim_id: str, transport=None) -> str:
    sim_path(sim_id)
    with run_lock(sim_id):
        return _compare(sim_id, transport)


def _compare(sim_id: str, transport=None) -> str:
    d = sim_path(sim_id)
    cfg, m = read(d / "simulation_config.json"), read(d / "manifest.json")
    done = [n for n in range(1, sw.ROUNDS + 1) if (rdir(sim_id, n) / "final_world_state.json").exists()]
    if len(done) < sw.ROUNDS:
        raise SimError(f"COMP-AGENT needs five accepted rounds; {len(done)} done.")
    if not any(x["type"] == "approve_compare" for x in decisions(sim_id)):
        raise SimError("COMP-AGENT needs a human approval after round 5: python -m agents.sim approve " + sim_id)
    out_dir = OUT_DIR / sim_id
    if (out_dir / "executive_summary.md").exists():
        raise SimError(f"outputs/{sim_id} already exists; deliverables are never overwritten.")
    init = read(d / "initial_world_state.json")
    finals = [read(rdir(sim_id, n) / "final_world_state.json") for n in done]
    quant = sw.quantitative_results(init, finals)
    rounds = []
    for n in done:
        rd = rdir(sim_id, n)
        res, upd, gen, ver, coach = (read(rd / FILES[s]) for s in STAGES)
        rounds.append({"round": n, "action": read(rd / "action.json"),
                       "reactions": [{k: x.get(k) for k in ("id", "actor", "reaction", "effective_round", "prior_refs")}
                                     for x in res["output"]["reactions"]],
                       "applied": [{k: x.get(k) for k in ("id", "source", "param", "shift", "rationale")} for x in upd["transition"]["applied"]],
                       "deferred": [{k: x.get(k) for k in ("id", "source", "param", "effective_round")} for x in upd["transition"]["deferred"]],
                       "rejected": [{"id": x.get("id"), "reason": x.get("reason")} for x in upd["transition"]["rejected"]],
                       "metric_changes": upd["transition"]["metric_changes"], "strategic_position": upd["updater"]["strategic_position"],
                       "company_response": gen["output"]["proposed_response"].get("action"),
                       "alternatives_not_simulated": gen["output"].get("alternatives", []),
                       "verification": {"verdict": ver["output"]["verdict"], "findings": ver["output"].get("findings", [])},
                       "coach": {"summary": coach["output"]["leadership_summary"],
                                 "refined": coach["output"]["refined_response"].get("action")}})
    t = transport or transport_for(cfg)
    job = {"job_id": f"{sim_id}-comp-a1", "simulation_id": sim_id, "round": None, "stage": "comp",
           "payload": {"objective": cfg["objective"], "original_action": cfg["initial_action"],
                       "initial_world": sw.brief(init), "rounds": rounds, "decisions": decisions(sim_id),
                       "quantitative_results": quant, "final_world": sw.brief(finals[-1]),
                       "pending_beyond_horizon": finals[-1]["pending"]}}
    fit(job)
    log("COMP-AGENT: final comparison")
    res = t.run("comp", job)
    out = res["output"]
    problem = sw.validate("comp", out, sim_id, None)
    if problem:
        raise SimError(f"COMP-AGENT output rejected: {problem}")
    write_new(d / "final_comparison.json", {"meta": {k: res.get(k) for k in ("job_id", "model", "effort", "max_tokens", "cost_usd", "mock")},
                                            "output": out})
    head = f"<!-- {sim_id}: simulated rehearsal, not a forecast. Source: simulation_rounds/{sim_id} -->\n\n"
    for name, key in (("executive_summary", "executive_summary_md"), ("strategic_recommendations", "strategic_recommendations_md"),
                      ("simulation_comparison", "simulation_comparison_md"), ("action_plan", "action_plan_md"),
                      ("contingencies_and_risks", "contingencies_and_risks_md"), ("opportunities", "opportunities_md")):
        write_new(out_dir / f"{name}.md", head + out[key].strip() + "\n")
    sig = []  # bold labels, like the other deliverables (no page-size headings)
    for s in out["monitoring_signals"]:
        sig += [f"**{s.get('indicator')}**", "", *[f"- **{k.replace('_', ' ').capitalize()}:** {s.get(k, '')}"
                for k in ("relevance", "data_source", "baseline", "threshold", "frequency", "action", "assumptions")], ""]
    write_new(out_dir / "monitoring_signals.md", head + "\n".join(sig))
    write_new(out_dir / "quantitative_results.json", quant)
    m["cost_usd"] = round(m["cost_usd"] + float(res.get("cost_usd", 0)), 4)
    m["status"] = "compared"
    save_manifest(sim_id, m)
    return f"COMP-AGENT done. Deliverables in outputs/{sim_id}/. Total simulation cost ${m['cost_usd']:.2f}."


AUTO_MAX_USD = 15.0  # agent-run's whole-simulation spend cap (5 rounds at their caps + one correction + COMP fit under it)


def auto(action_or_id: str, objective: str | None = None, surprise: bool = False, mock: bool = False,
         max_cost: float = AUTO_MAX_USD, transport=None) -> str:
    """`agent-run`: start (or resume) and run all five rounds AND COMP-AGENT with a standing approval.

    Each gate is still recorded as a decision event (approved_by "agent-run"), so the record shows who approved.
    It stops for a human only when it must: the verifier failed a round twice (PAUSED), a stage could not finish
    (INTERRUPTED), or the whole-simulation spend reached `max_cost`. `auto <sim_id>` resumes from where it stopped.
    """
    if re.fullmatch(r"srs-[0-9TZ]+(-[a-z0-9]+)*", action_or_id.strip()):
        sim_id = action_or_id.strip()
        if not (sim_path(sim_id) / "manifest.json").exists():
            raise SimError(f"{sim_id} not found")
    else:
        msg = start(action_or_id, objective, surprise, mock)
        print(msg, flush=True)
        sim_id = re.match(r"Simulation (\S+) initialised", msg).group(1)
    with run_lock(sim_id):  # held for the whole agent-run; the inner run_round/compare calls re-enter it
        return _auto_loop(sim_id, max_cost, transport)


def _auto_loop(sim_id: str, max_cost: float, transport) -> str:
    by = "agent-run (standing approval)"
    m = read(sim_path(sim_id) / "manifest.json")
    m["approval_mode"] = "agent-run"
    save_manifest(sim_id, m)
    for _ in range(3 * sw.ROUNDS + 3):  # bounded: run + approve per round, then COMP (resumes need a few more)
        m = read(sim_path(sim_id) / "manifest.json")
        st = m["status"]
        if st == "compared":
            return f"AGENT-RUN DONE: {sim_id}, all {sw.ROUNDS} rounds and COMP-AGENT complete. Total ${m['cost_usd']:.2f}."
        if st in ("stopped", "needs_human"):
            return f"AGENT-RUN STOPPED: {sim_id} is {st}; it needs a person. See `python -m agents.sim status {sim_id}`."
        if m["cost_usd"] >= max_cost:
            return f"AGENT-RUN STOPPED: spend ${m['cost_usd']:.2f} reached the ${max_cost:.2f} cap. Resume with `auto {sim_id}`."
        if st == "awaiting_approval":
            print(approve(sim_id, note="auto-approved by agent-run", by=by), flush=True)
        elif st == "awaiting_compare_approval":
            print(approve(sim_id, note="auto-approved by agent-run", by=by), flush=True)
        elif st == "complete":
            print(compare(sim_id, transport=transport), flush=True)
        else:  # ready / interrupted / running: run (or resume) the current round
            out = run_round(sim_id, transport=transport)
            print(out, flush=True)
            if out.startswith(("PAUSED", "INTERRUPTED")):
                return f"AGENT-RUN STOPPED in round {m['current_round']}: {out.splitlines()[0]}\nResume with `auto {sim_id}` once fixed."
    return f"AGENT-RUN STOPPED: {sim_id} did not finish in the expected number of steps (status {read(sim_path(sim_id) / 'manifest.json')['status']})."


def status(sim_id: str) -> str:
    m = read(sim_path(sim_id) / "manifest.json")
    out = {k: m[k] for k in ("simulation_id", "status", "current_round", "rounds", "cost_usd", "next_action")}
    out["running_in"] = lock_holder(sim_id)  # None = no run is active
    return json.dumps(out, indent=1)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m agents.sim")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start")
    s.add_argument("action")
    s.add_argument("--objective")
    s.add_argument("--surprise", action="store_true")
    s.add_argument("--mock", action="store_true")
    r = sub.add_parser("run")
    r.add_argument("sim_id")
    r.add_argument("--accept-failed", action="store_true")
    a = sub.add_parser("approve")
    a.add_argument("sim_id")
    a.add_argument("--action")
    a.add_argument("--note", default="")
    a.add_argument("--assume", action="append")
    u = sub.add_parser("auto", help="agent-run: all 5 rounds + COMP with a standing approval")
    u.add_argument("action_or_id", help="the strategic action, or a simulation id to resume")
    u.add_argument("--objective")
    u.add_argument("--surprise", action="store_true")
    u.add_argument("--mock", action="store_true")
    u.add_argument("--max-cost", type=float, default=AUTO_MAX_USD)
    k = sub.add_parser("unlock", help="clear a run lock left by a process that is gone")
    k.add_argument("sim_id")
    k.add_argument("--force", action="store_true")
    for name in ("stop", "compare", "status"):
        x = sub.add_parser(name)
        x.add_argument("sim_id")
        if name == "stop":
            x.add_argument("--note", default="")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "start":
            print(start(args.action, args.objective, args.surprise, args.mock))
        elif args.cmd == "run":
            print(run_round(args.sim_id, args.accept_failed))
        elif args.cmd == "auto":
            print(auto(args.action_or_id, args.objective, args.surprise, args.mock, args.max_cost))
        elif args.cmd == "approve":
            print(approve(args.sim_id, args.action, args.note, args.assume))
        elif args.cmd == "stop":
            print(stop(args.sim_id, args.note))
        elif args.cmd == "unlock":
            print(unlock(args.sim_id, args.force))
        elif args.cmd == "compare":
            print(compare(args.sim_id))
        else:
            print(status(args.sim_id))
    except SimError as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
