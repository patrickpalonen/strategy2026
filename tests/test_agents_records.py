"""Offline tests for sharing simulation records through the srs-records branch (agents/records.py).
A local bare repo stands in for GitHub; two clones stand in for two teammates' machines."""
import json
import subprocess

import pytest

from agents import records


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def two_machines(tmp_path):
    remote = tmp_path / "github.git"
    git(tmp_path, "init", "-q", "--bare", str(remote))
    seed = tmp_path / "seed"
    git(tmp_path, "clone", "-q", str(remote), str(seed))
    for k, v in (("user.name", "t"), ("user.email", "t@example.com")):
        git(seed, "config", k, v)
    (seed / "README.md").write_text("main\n")
    git(seed, "add", "README.md")
    git(seed, "commit", "-q", "-m", "init")
    git(seed, "push", "-q", "origin", "HEAD:main")
    machines = []
    for name in ("patrick", "veikka"):
        d = tmp_path / name
        git(tmp_path, "clone", "-q", "-b", "main", str(remote), str(d))
        for k, v in (("user.name", name), ("user.email", f"{name}@example.com")):
            git(d, "config", k, v)
        machines.append(d)
    return machines


def make_run(root, sim, status="compared", updated="2026-11-29T10:00:00+00:00"):
    d = root / "simulation_rounds" / sim
    (d / "round_01").mkdir(parents=True)
    (d / "manifest.json").write_text(json.dumps({"simulation_id": sim, "status": status, "updated": updated}))
    (d / "decisions.jsonl").write_text('{"type": "approve"}\n')
    (d / "round_01" / "round_summary.md").write_text("**Round 1 of 5**\n")
    o = root / "outputs" / sim
    o.mkdir(parents=True)
    (o / "executive_summary.md").write_text("Bottom line.\n")


def test_publish_then_sync_shows_the_run_on_the_other_machine(two_machines):
    pat, vk = two_machines
    make_run(pat, "srs-20261129T104606Z")
    head, status = git(pat, "rev-parse", "HEAD"), git(pat, "status", "--short")
    assert "Published" in records.publish(["srs-20261129T104606Z"], pat)
    # the publisher's checkout, branch and staged files are untouched
    assert git(pat, "rev-parse", "HEAD") == head and git(pat, "status", "--short") == status
    assert "1 run(s) added" in records.sync(vk)
    assert (vk / "outputs" / "srs-20261129T104606Z" / "executive_summary.md").read_text() == "Bottom line.\n"
    assert (vk / "simulation_rounds" / "srs-20261129T104606Z" / "round_01" / "round_summary.md").exists()
    assert "already up to date" in records.publish(["srs-20261129T104606Z"], pat)


def test_both_machines_publish_and_nothing_is_lost(two_machines):
    pat, vk = two_machines
    make_run(pat, "srs-20261129T100000Z")
    make_run(vk, "srs-20261129T110000Z")
    records.publish(["srs-20261129T100000Z"], pat)
    records.publish(["srs-20261129T110000Z"], vk)  # builds on Patrick's commit (fetches first)
    records.sync(pat)
    records.sync(vk)
    for m in two_machines:
        assert {p.name for p in (m / "outputs").iterdir()} == {"srs-20261129T100000Z", "srs-20261129T110000Z"}


def test_sync_moves_progress_forward_but_never_back_or_over_a_live_run(two_machines):
    pat, vk = two_machines
    sim = "srs-20261129T120000Z"
    make_run(pat, sim, status="running", updated="2026-11-29T12:00:00+00:00")
    records.publish([sim], pat)
    records.sync(vk)
    man = pat / "simulation_rounds" / sim / "manifest.json"
    man.write_text(json.dumps({"simulation_id": sim, "status": "compared", "updated": "2026-11-29T13:00:00+00:00"}))
    records.publish([sim], pat)
    assert "1 updated" in records.sync(vk)
    assert json.loads((vk / "simulation_rounds" / sim / "manifest.json").read_text())["status"] == "compared"
    # an older remote manifest never replaces a newer local one
    man.write_text(json.dumps({"simulation_id": sim, "status": "running", "updated": "2026-11-29T11:00:00+00:00"}))
    records.publish([sim], pat)
    records.sync(vk)
    assert json.loads((vk / "simulation_rounds" / sim / "manifest.json").read_text())["status"] == "compared"
    # a run that is live on this machine is never touched by sync
    lock = vk / "data" / "cache" / "srs-locks" / f"{sim}.lock"
    lock.parent.mkdir(parents=True)
    lock.write_text("{}")
    man.write_text(json.dumps({"simulation_id": sim, "status": "stopped", "updated": "2026-11-29T14:00:00+00:00"}))
    records.publish([sim], pat)
    records.sync(vk)
    assert json.loads((vk / "simulation_rounds" / sim / "manifest.json").read_text())["status"] == "compared"


def test_mock_runs_stay_local_and_failures_never_raise(two_machines, monkeypatch):
    pat, _ = two_machines
    make_run(pat, "srs-20261129T130000Z-mock")
    assert "Nothing to publish" in records.publish(["srs-20261129T130000Z-mock"], pat)
    assert records.publish_quietly("srs-20261129T130000Z-mock", pat) == ""
    make_run(pat, "srs-20261129T140000Z")
    monkeypatch.setattr(records, "REMOTE", "no-such-remote")
    assert "Not shared yet" in records.publish_quietly("srs-20261129T140000Z", pat)


def test_publish_runs_the_secret_check(two_machines):
    pat, _ = two_machines
    git(pat, "config", "core.hooksPath", str(records.ROOT / ".githooks"))
    make_run(pat, "srs-20261129T150000Z")
    (pat / "outputs" / "srs-20261129T150000Z" / "leak.md").write_text("OPENROUTER_API_KEY=sk-or-" + "a" * 40 + "\n")
    with pytest.raises(records.RecordsError, match="pre-commit"):
        records.publish(["srs-20261129T150000Z"], pat)
