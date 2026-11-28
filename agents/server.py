"""Maritime entry point: a tiny HTTP server for one agent (role from AGENT_ROLE).

Maritime contract (https://maritime.sh/docs/frameworks/custom.md):
  GET  /health -> any 2xx, fast
  POST /chat   -> {"message": ...} in, {"response": ...} out within 30 s
A cycle can take longer than 30 s, so /chat starts it in the background and replies at once.
Send "status" to get the last result.

SRS jobs (agents/srs.py): "srs <job_id>" runs an uploaded job, "srs-status <job_id>" reports on it (free).
"""
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from agents import common as c
from agents import srs
from agents.run import run_role

_state = {"busy": False, "last": "No cycle has run yet.", "job": None}
ROLES = ("generator", "verifier", "coach", "responder", "updater", "comparison")
CYCLE_ROLES = ("generator", "verifier", "coach")  # the prompt-improvement loop
_lock = threading.Lock()


def _cycle():
    try:
        _state["last"] = run_role(c.ROLE)
    except Exception as e:  # report, never crash the server
        _state["last"] = f"{type(e).__name__}: {c._redact(str(e))}"
    finally:
        _state["busy"] = False


def _job(job_id: str):
    try:
        _state["last"] = srs.run_job_file(job_id)
    finally:
        _state["busy"], _state["job"] = False, None


def handle_srs(message: str) -> str:
    cmd, _, job_id = message.strip().partition(" ")
    job_id = job_id.strip()
    if not srs.JOB_ID.fullmatch(job_id):
        return f"[{c.ROLE}] SRS bad job id"
    if cmd == "srs-status":
        return f"[{c.ROLE}] " + srs.job_status(job_id, _state["job"] == job_id)
    with _lock:
        status = srs.job_status(job_id, _state["job"] == job_id)
        if " done " in status or " running " in status:
            return f"[{c.ROLE}] {status}"
        if _state["busy"]:
            return f"[{c.ROLE}] SRS busy: another cycle or job is running"
        _state["busy"], _state["job"] = True, job_id
    threading.Thread(target=_job, args=(job_id,), daemon=True).start()
    return f"[{c.ROLE}] SRS started {job_id}"


def handle_message(message: str) -> str:
    if message.strip().lower().startswith(("srs ", "srs-status ")):
        return handle_srs(message.strip())
    if "status" in message.lower():
        return f"[{c.ROLE}] {'Busy. ' if _state['busy'] else ''}Last result: {_state['last']}"
    if c.ROLE not in CYCLE_ROLES:
        return f"[{c.ROLE}] This agent runs SRS jobs only (send 'srs <job_id>')."
    with _lock:
        if _state["busy"]:
            return f"[{c.ROLE}] A cycle is already running. Send 'status' later."
        _state["busy"] = True
    threading.Thread(target=_cycle, daemon=True).start()
    return f"[{c.ROLE}] Cycle started. Send 'status' for the result."


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, payload: dict):
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"ok": True, "role": c.ROLE, "busy": _state["busy"]})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/chat":
            return self._send(404, {"error": "not found"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except ValueError:
            body = {}
        self._send(200, {"response": handle_message(str(body.get("message", "")))})

    def log_message(self, *args):  # keep logs quiet (and free of request bodies)
        pass


def main():
    if c.ROLE not in ROLES:
        raise SystemExit(f"Set AGENT_ROLE to one of {', '.join(ROLES)}.")
    effort = c.reasoning_effort()  # fail at startup on a bad AGENT_REASONING_EFFORT, not mid-cycle
    port = int(os.getenv("PORT", "8080"))
    print(f"{c.ROLE}-agent listening on 0.0.0.0:{port} (mock={c.MOCK}, effort={effort}, "
          f"max_tokens={c.MAX_TOKENS}, cycle_budget=${c.CYCLE_BUDGET_USD})", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
