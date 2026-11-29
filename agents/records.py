"""Share simulation records between everyone's UI through one GitHub branch: `srs-records`.

    python -m agents.records publish <sim_id> [<sim_id> ...]   # push these runs' records + deliverables
    python -m agents.records publish --all                      # every real (non-mock) run on this machine
    python -m agents.records sync                               # fetch everyone's runs into this checkout

Publishing builds the commit in a temporary git index, so it never touches anyone's checkout, branch or staged
files, and it runs the repo's pre-commit secret check on exactly what it pushes. It retries when someone else
pushed first. Syncing only ADDS what this machine doesn't have (and refreshes the manifest and decision log of
runs that aren't running here), never deletes, and never overwrites a run's other files. Mock runs (`-mock`)
stay local. Nothing here raises into a simulation run: a failed publish is reported and retried next time.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRANCH = "srs-records"
REMOTE = os.getenv("SRS_RECORDS_REMOTE", "origin")
FOLDERS = ("simulation_rounds", "outputs")
MUTABLE = ("manifest.json", "decisions.jsonl")  # the only files of a run that change after they are written


class RecordsError(RuntimeError):
    pass


def _git(*args: str, root: Path = ROOT, env: dict | None = None, binary: bool = False):
    p = subprocess.run(["git", *args], cwd=root, capture_output=True, env={**os.environ, **(env or {})},
                       text=not binary, timeout=120)
    if p.returncode != 0:
        err = p.stderr if not binary else p.stderr.decode("utf-8", "replace")
        raise RecordsError(f"git {args[0]} failed: {err.strip()[:300]}")
    return p.stdout if binary else p.stdout.strip()


def _fetch(root: Path) -> str | None:
    """Fetch the records branch; returns its commit, or None if it doesn't exist yet."""
    if not _git("ls-remote", "--heads", REMOTE, BRANCH, root=root):
        return None
    _git("fetch", "-q", REMOTE, f"+refs/heads/{BRANCH}:refs/remotes/{REMOTE}/{BRANCH}", root=root)
    return _git("rev-parse", f"refs/remotes/{REMOTE}/{BRANCH}", root=root)


def shareable(sim_id: str) -> bool:
    return sim_id.startswith("srs-") and not sim_id.endswith("-mock")


def publish(sim_ids: list[str], root: Path = ROOT) -> str:
    """Push the given runs' folders to `srs-records` (fast-forward only; retried if someone pushed first)."""
    paths = [f"{folder}/{s}" for s in sim_ids if shareable(s) for folder in FOLDERS if (root / folder / s).is_dir()]
    if not paths:
        return "Nothing to publish (no real runs given)."
    for attempt in range(4):
        parent = _fetch(root)
        with tempfile.TemporaryDirectory() as tmp:
            env = {"GIT_INDEX_FILE": str(Path(tmp) / "index")}
            _git("read-tree", *([parent] if parent else ["--empty"]), root=root, env=env)
            _git("add", "-f", "--", *paths, root=root, env=env)  # -f: these folders may be gitignored locally
            if parent and not _git("diff", "--cached", "--name-only", parent, root=root, env=env):
                return f"{', '.join(sim_ids)}: already up to date on {BRANCH}."
            hook = subprocess.run(["git", "hook", "run", "--ignore-missing", "pre-commit"], cwd=root,
                                  env={**os.environ, **env}, capture_output=True, text=True)
            if hook.returncode != 0:  # the same secret check a normal commit gets
                raise RecordsError("pre-commit check refused the records: " + (hook.stdout + hook.stderr).strip()[:300])
            tree = _git("write-tree", root=root, env=env)
        msg = f"records: {', '.join(sim_ids)}"
        commit = _git("commit-tree", tree, *(["-p", parent] if parent else []), "-m", msg, root=root)
        try:
            _git("push", "-q", REMOTE, f"{commit}:refs/heads/{BRANCH}", root=root)
            return f"Published {', '.join(sim_ids)} to {BRANCH} ({commit[:7]})."
        except RecordsError as e:
            if "rejected" not in str(e) and "fetch first" not in str(e) and "non-fast-forward" not in str(e):
                raise
    raise RecordsError(f"Could not publish to {BRANCH}: others kept pushing; try again.")


def publish_quietly(sim_id: str, root: Path = ROOT) -> str:
    """For the orchestrator: never raises, so sharing can't break or slow down a run's result."""
    if not shareable(sim_id) or os.getenv("SRS_PUBLISH", "1") == "0":
        return ""
    try:
        return publish([sim_id], root)
    except (RecordsError, OSError, subprocess.TimeoutExpired) as e:
        return f"Not shared yet ({e}); it will be shared with the next update, or run `python -m agents.records publish {sim_id}`."


def _running_here(sim_id: str, root: Path) -> bool:
    lock = root / "data" / "cache" / "srs-locks" / f"{sim_id}.lock"
    return lock.exists()


def sync(root: Path = ROOT) -> str:
    """Bring everyone's published runs into this checkout so the UI lists them."""
    head = _fetch(root)
    if not head:
        return f"No {BRANCH} branch yet; nothing to sync."
    files = _git("ls-tree", "-r", "--name-only", head, "--", *FOLDERS, root=root).splitlines()
    added, refreshed = set(), set()
    for f in files:
        parts = f.split("/")
        if len(parts) < 3 or not shareable(parts[1]):
            continue
        sim, local = parts[1], root / f
        if local.exists():
            if parts[-1] not in MUTABLE or _running_here(sim, root):
                continue
            remote = _git("show", f"{head}:{f}", root=root, binary=True)
            if remote == local.read_bytes() or not _newer(parts[-1], remote, local):
                continue
            local.write_bytes(remote)
            refreshed.add(sim)
        else:
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes(_git("show", f"{head}:{f}", root=root, binary=True))
            added.add(sim)
    return (f"Synced from {BRANCH}: {len(added)} run(s) added, {len(refreshed - added)} updated."
            + (f" New: {', '.join(sorted(added))}." if added else ""))


def _newer(name: str, remote: bytes, local: Path) -> bool:
    """Only move a run's mutable files forward in time, never back."""
    try:
        if name == "manifest.json":
            return json.loads(remote).get("updated", "") > json.loads(local.read_text(encoding="utf-8")).get("updated", "")
        return len(remote) > local.stat().st_size  # decisions.jsonl is append-only
    except (ValueError, OSError):
        return False


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if argv[:1] == ["sync"]:
            print(sync())
        elif argv[:1] == ["publish"]:
            ids = argv[1:]
            if ids == ["--all"]:
                ids = sorted(p.name for p in (ROOT / "simulation_rounds").glob("srs-*") if shareable(p.name))
            print(publish(ids))
        else:
            print(__doc__)
            sys.exit(2)
    except RecordsError as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
