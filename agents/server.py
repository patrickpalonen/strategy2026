"""Maritime entry point: a tiny HTTP server for one agent (role from AGENT_ROLE).

Maritime contract (https://maritime.sh/docs/frameworks/custom.md):
  GET  /health -> any 2xx, fast
  POST /chat   -> {"message": ...} in, {"response": ...} out within 30 s
A cycle can take longer than 30 s, so /chat starts it in the background and replies at once.
Send "status" to get the last result.
"""
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from agents import common as c
from agents.run import run_role

_state = {"busy": False, "last": "No cycle has run yet."}
_lock = threading.Lock()


def _cycle():
    try:
        _state["last"] = run_role(c.ROLE)
    except Exception as e:  # report, never crash the server
        _state["last"] = f"{type(e).__name__}: {c._redact(str(e))}"
    finally:
        _state["busy"] = False


def handle_message(message: str) -> str:
    if "status" in message.lower():
        return f"[{c.ROLE}] {'Busy. ' if _state['busy'] else ''}Last result: {_state['last']}"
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
    if c.ROLE not in ("generator", "verifier", "coach"):
        raise SystemExit("Set AGENT_ROLE to generator, verifier or coach.")
    effort = c.reasoning_effort()  # fail at startup on a bad AGENT_REASONING_EFFORT, not mid-cycle
    port = int(os.getenv("PORT", "8080"))
    print(f"{c.ROLE}-agent listening on 0.0.0.0:{port} (mock={c.MOCK}, effort={effort}, "
          f"max_tokens={c.MAX_TOKENS}, cycle_budget=${c.CYCLE_BUDGET_USD})", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
