"""Agent loop tests: a full Generator -> Verifier -> Coach cycle in mock mode, against a local
bare git repo standing in for GitHub. No network, no API calls, no cost."""
import json
import subprocess
import urllib.request
from pathlib import Path

import pytest

from agents import coach, common, generator, server, verifier

REPO_ROOT = Path(__file__).resolve().parent.parent


def sh(*args, cwd):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def origin(tmp_path, monkeypatch):
    """A bare 'origin' repo seeded with the real prompt, task and version log."""
    seed = tmp_path / "seed"
    for rel in ("agents/generator/prompt.md", "agents/generator/task.md", "agents/generator/rulebook.md",
                "versions/README.md"):
        (seed / rel).parent.mkdir(parents=True, exist_ok=True)
        (seed / rel).write_text((REPO_ROOT / rel).read_text(encoding="utf-8"), encoding="utf-8")
    sh("git", "init", "-q", "-b", "main", cwd=seed)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "add", ".", cwd=seed)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "seed", cwd=seed)
    bare = tmp_path / "origin.git"
    sh("git", "clone", "-q", "--bare", str(seed), str(bare), cwd=tmp_path)

    monkeypatch.setattr(common, "MOCK", True)
    monkeypatch.setattr(common, "GIT_REMOTE", str(bare))
    monkeypatch.setattr(common, "GIT_TOKEN", "")
    key = tmp_path / "answer_key.md"
    key.write_text("# Answer key\n1. Names a customer and a measurable value.\n2. Every rule has a reason.\n")
    monkeypatch.setattr(verifier, "ANSWER_KEY_PATH", key)
    return bare


def as_role(monkeypatch, tmp_path, role):
    """Give each agent its own data dir and clone, like separate VMs."""
    data = tmp_path / f"vm-{role}"
    monkeypatch.setattr(common, "DATA_DIR", data)
    monkeypatch.setattr(common, "WORKDIR", data / "work")
    return data


def show(bare, ref, path):
    return subprocess.run(["git", "show", f"{ref}:{path}"], cwd=bare, capture_output=True, text=True).stdout


def test_full_cycle_ends_in_promotion_request(origin, tmp_path, monkeypatch):
    as_role(monkeypatch, tmp_path, "generator")
    assert "pushed to agent/generator" in generator.run_cycle()
    drafts = sh("git", "ls-tree", "--name-only", "agent/generator", "drafts/", cwd=origin).splitlines()
    assert len(drafts) == 1 and drafts[0].startswith("drafts/agent-")

    as_role(monkeypatch, tmp_path, "verifier")
    assert verifier.run_cycle().startswith("APPROVED")
    result = common.json_block(show(origin, "agent/verifier", "draft-results/draft-results.md"))
    assert result["status"] == "APPROVED" and result["draft_path"] == drafts[0]
    assert all(r["passes"] == 3 for r in result["criteria"])
    assert "already verified" in verifier.run_cycle()  # same draft is not judged (or paid for) twice

    coach_data = as_role(monkeypatch, tmp_path, "coach")
    out = coach.run_cycle()
    assert "Promotion request saved" in out
    branch = f"agent/coach-{result['cycle']}"
    prompt = show(origin, branch, "agents/generator/prompt.md")
    v = int((REPO_ROOT / "agents/generator/prompt.md").read_text(encoding="utf-8").split()[1])
    assert prompt.startswith(f"Version: {v + 1}")
    log = show(origin, branch, "versions/README.md")
    assert log.count(": Current") == 1  # exactly one Current entry, the new one
    changed = sh("git", "diff", "--name-only", "main", branch, cwd=origin).splitlines()
    assert sorted(changed) == ["agents/generator/prompt.md", "versions/README.md"]  # nothing else touched
    assert list((coach_data / "promotion-requests").glob("*.md"))
    assert "already exists" in coach.run_cycle()  # never opens the same request twice
    assert show(origin, "main", "agents/generator/prompt.md").startswith(f"Version: {v}\n")  # main untouched


def test_verifier_refuses_without_answer_key(origin, tmp_path, monkeypatch):
    monkeypatch.setattr(verifier, "ANSWER_KEY_PATH", tmp_path / "missing.md")
    as_role(monkeypatch, tmp_path, "verifier")
    with pytest.raises(RuntimeError, match="Answer key not found"):
        verifier.run_cycle()


def test_verifier_refuses_key_without_numbered_criteria(tmp_path):
    key = tmp_path / "k.md"
    key.write_text("We like good ideas.")
    with pytest.raises(RuntimeError, match="no numbered criteria"):
        verifier.load_answer_key(key)


def _verify_with_votes(origin, tmp_path, monkeypatch, votes):
    as_role(monkeypatch, tmp_path, "generator")
    generator.run_cycle()
    as_role(monkeypatch, tmp_path, "verifier")
    replies = iter(votes)
    monkeypatch.setattr(common, "ask_json", lambda *a, **k: next(replies))
    out = verifier.run_cycle()
    return out, common.json_block(show(origin, "agent/verifier", "draft-results/draft-results.md"))


def _vote(p1=True, p2=True, ev="quote"):
    return {"criteria": [{"id": 1, "pass": p1, "evidence": ev, "note": "n"}, {"id": 2, "pass": p2, "evidence": ev, "note": "n"}]}


def test_one_failing_run_rejects(origin, tmp_path, monkeypatch):
    out, result = _verify_with_votes(origin, tmp_path, monkeypatch, [_vote(), _vote(p2=False), _vote()])
    assert out.startswith("REJECTED") and result["status"] == "REJECTED"


def test_verifier_stops_paying_after_first_failure(origin, tmp_path, monkeypatch):
    calls = []
    votes = iter([_vote(p1=False), _vote(), _vote()])

    def counting(*a, **k):
        calls.append(1)
        return next(votes)

    as_role(monkeypatch, tmp_path, "generator")
    generator.run_cycle()
    as_role(monkeypatch, tmp_path, "verifier")
    monkeypatch.setattr(common, "ask_json", counting)
    assert verifier.run_cycle().startswith("REJECTED")
    assert len(calls) == 1  # runs 2 and 3 skipped: they could not change the outcome


def test_pass_without_evidence_rejects(origin, tmp_path, monkeypatch):
    out, result = _verify_with_votes(origin, tmp_path, monkeypatch, [_vote(), _vote(ev=""), _vote()])
    assert out.startswith("REJECTED") and any("evidence" in p for p in result["problems"])


def test_verdict_skipping_a_criterion_rejects(origin, tmp_path, monkeypatch):
    partial = {"criteria": [{"id": 1, "pass": True, "evidence": "q"}]}
    out, _ = _verify_with_votes(origin, tmp_path, monkeypatch, [_vote(), partial, _vote()])
    assert out.startswith("REJECTED")


def test_coach_does_nothing_when_rejected(origin, tmp_path, monkeypatch):
    _verify_with_votes(origin, tmp_path, monkeypatch, [_vote(p1=False)] * 3)
    as_role(monkeypatch, tmp_path, "coach")
    monkeypatch.setattr(common, "ask_json", lambda *a, **k: pytest.fail("coach must not spend on a rejected draft"))
    assert "Nothing to promote" in coach.run_cycle()


def test_generator_sends_fixed_rulebook_before_coached_prompt(origin, tmp_path, monkeypatch):
    as_role(monkeypatch, tmp_path, "generator")
    seen = {}
    real = common.ask_json

    def spy(budget, system, prompt, mock_reply, **k):
        seen["system"] = system
        return real(budget, system, prompt, mock_reply, **k)
    monkeypatch.setattr(common, "ask_json", spy)
    generator.run_cycle()
    assert seen["system"].startswith("# GeneratorAgent rulebook")
    assert seen["system"].index("## Scope") < seen["system"].index("You are GeneratorAgent")


def test_cycle_budget_blocks_the_call(tmp_path, monkeypatch):
    monkeypatch.setattr(common, "DATA_DIR", tmp_path)
    monkeypatch.setattr(common, "CYCLE_BUDGET_USD", 0.0001)
    b = common.Budget("generator")
    b.start_cycle()
    with pytest.raises(common.BudgetExceeded, match="cycle budget"):
        common.ask_json(b, "system", "prompt", mock_reply={})


def test_daily_limits_and_stop_file(tmp_path, monkeypatch):
    monkeypatch.setattr(common, "DATA_DIR", tmp_path)
    monkeypatch.setattr(common, "MAX_CYCLES_PER_DAY", 1)
    common.Budget("coach").start_cycle()
    with pytest.raises(common.BudgetExceeded, match="cycle limit"):
        common.Budget("coach").start_cycle()  # state persists across runs
    (tmp_path / "STOP").touch()
    with pytest.raises(common.BudgetExceeded, match="STOP"):
        common.Budget("verifier").start_cycle()


def test_real_call_sends_reasoning_effort_and_no_temperature(tmp_path, monkeypatch):
    """Checks what actually reaches the OpenAI SDK, one level below core.llm."""
    from types import SimpleNamespace

    import openai as openai_mod
    from core import config, llm

    seen = {}

    def fake_create(**kwargs):
        seen.update(kwargs)
        choice = SimpleNamespace(message=SimpleNamespace(content='{"ok": true}'), finish_reason="stop")
        return SimpleNamespace(choices=[choice], usage=SimpleNamespace(prompt_tokens=100, completion_tokens=50))

    monkeypatch.setattr(config, "OPENROUTER_API_KEY", "test-key")
    monkeypatch.setattr(llm, "_client", SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=fake_create))))
    monkeypatch.setattr(common, "MOCK", False)
    monkeypatch.setattr(common, "DATA_DIR", tmp_path)
    monkeypatch.setattr(common, "EFFORT", "high")
    b = common.Budget("generator")
    b.start_cycle()
    assert common.ask_json(b, "system", "prompt", mock_reply={}, model="anthropic/claude-opus-5.5") == {"ok": True}
    assert seen["model"] == "anthropic/claude-opus-5.5"
    assert seen["extra_body"] == {"reasoning": {"effort": "high", "exclude": True}}
    assert seen["temperature"] is openai_mod.NOT_GIVEN  # omitted: Opus 5.5 doesn't support temperature
    assert seen["max_tokens"] == common.MAX_TOKENS
    assert b.spent == pytest.approx((100 * common.PRICE_IN + 50 * common.PRICE_OUT) / 1_000_000)


def test_effort_escalation_needs_explicit_opt_in(monkeypatch):
    monkeypatch.setattr(common, "ALLOW_ESCALATION", False)
    assert common.reasoning_effort("high") == "high"
    for level in ("xhigh", "max"):
        with pytest.raises(ValueError, match="AGENT_ALLOW_EFFORT_ESCALATION"):
            common.reasoning_effort(level)
    with pytest.raises(ValueError, match="must be one of"):
        common.reasoning_effort("extreme")
    monkeypatch.setattr(common, "ALLOW_ESCALATION", True)
    assert common.reasoning_effort("max") == "max"


def test_git_errors_never_show_the_token(tmp_path, monkeypatch):
    monkeypatch.setattr(common, "GIT_TOKEN", "secret-token-123")
    monkeypatch.setattr(common, "GIT_REMOTE", "https://example.invalid/repo.git")
    with pytest.raises(common.GitError) as exc:
        common.git("ls-remote", "https://example.invalid/repo.git", cwd=tmp_path)
    assert "secret-token-123" not in str(exc.value)


def test_server_health_and_chat(monkeypatch):
    monkeypatch.setattr(common, "ROLE", "generator")
    monkeypatch.setattr(server, "run_role", lambda role: "done")
    monkeypatch.setattr(server, "_cycle", lambda: server._state.update(busy=False, last="done"))
    httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    import threading
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    try:
        health = json.loads(urllib.request.urlopen(f"{base}/health", timeout=5).read())
        assert health["ok"] and health["role"] == "generator"
        req = urllib.request.Request(f"{base}/chat", data=json.dumps({"message": "run one cycle"}).encode(),
                                     headers={"Content-Type": "application/json"})
        reply = json.loads(urllib.request.urlopen(req, timeout=5).read())
        assert "Cycle started" in reply["response"]
    finally:
        httpd.shutdown()


def _threshold_key(tmp_path, monkeypatch, k):
    key = tmp_path / "answer_key.md"
    key.write_text(f"1. A.\n2. B.\n3. Approval rule: approved only if at least {k} of criteria 1-2 pass.\n")
    monkeypatch.setattr(verifier, "ANSWER_KEY_PATH", key)


def test_approval_rule_is_parsed_not_judged(tmp_path, monkeypatch):
    _threshold_key(tmp_path, monkeypatch, 1)
    judged, k, rule = verifier.split_approval_rule(verifier.load_answer_key())
    assert [n for n, _ in judged] == [1, 2] and k == 1 and rule[0] == 3


def test_approval_rule_approves_above_threshold(origin, tmp_path, monkeypatch):
    _threshold_key(tmp_path, monkeypatch, 1)
    out, result = _verify_with_votes(origin, tmp_path, monkeypatch, [_vote(p2=False), _vote(), _vote()])
    assert out.startswith("APPROVED")
    assert [r["passes"] for r in result["criteria"]] == [3, 2, 3]  # criterion 2 failed once; rule 3 passed


def test_approval_rule_rejects_below_threshold_and_stops_early(origin, tmp_path, monkeypatch):
    _threshold_key(tmp_path, monkeypatch, 2)
    out, result = _verify_with_votes(origin, tmp_path, monkeypatch, [_vote(p2=False), _vote(), _vote()])
    assert out.startswith("REJECTED") and result["criteria"][0]["runs"] == 1  # stopped after run 1


def test_shape_check_rejects_old_rule_list_drafts():
    assert generator.MOCK_IDEA and common.valid_idea(generator.MOCK_IDEA) is None
    old = {"title": "t", "rules": [{"rule": "r", "reason": "r", "job": "j"}]}
    assert common.valid_idea(old) == "missing move"
    one_round = {**generator.MOCK_IDEA, "rounds": generator.MOCK_IDEA["rounds"][:1]}
    assert "2 rounds" in common.valid_idea(one_round)


def _fake_maritime(monkeypatch, replies):
    """replies: list of (message_expected, reply) consumed in order; records paid sends."""
    from agents import loop
    sent = []
    it = iter(replies)

    def chat_once(agent, message):
        expected, reply = next(it)
        assert message == expected
        if message == "run one cycle":
            sent.append(agent)
        return reply
    monkeypatch.setattr(loop, "chat_once", chat_once)
    monkeypatch.setattr(loop.time, "sleep", lambda s: None)
    return loop, sent


def test_loop_does_not_resend_when_first_message_arrived(monkeypatch):
    loop, sent = _fake_maritime(monkeypatch, [
        ("status", "[generator] Last result: old"),
        ("run one cycle", None),                      # Maritime timed out...
        ("status", "[generator] Busy. Last result: old"),  # ...but the cycle did start
    ])
    assert loop.start_cycle("gen-agent") == "[generator] Last result: old"
    assert sent == ["gen-agent"]


def test_loop_resends_once_when_first_message_was_lost(monkeypatch):
    loop, sent = _fake_maritime(monkeypatch, [
        ("status", "[generator] Last result: old"),
        ("run one cycle", None),
        ("status", "[generator] Last result: old"),   # nothing changed: it never arrived
        ("run one cycle", "[generator] Cycle started. Send 'status' for the result."),
    ])
    loop.start_cycle("gen-agent")
    assert sent == ["gen-agent", "gen-agent"]


def test_loop_refuses_a_busy_agent(monkeypatch):
    loop, sent = _fake_maritime(monkeypatch, [("status", "[generator] Busy. Last result: old")])
    with pytest.raises(loop.LoopError, match="already running"):
        loop.start_cycle("gen-agent")
    assert sent == []


def test_loop_wait_done_handles_identical_result_text(monkeypatch):
    loop, _ = _fake_maritime(monkeypatch, [
        ("status", "[generator] Busy. Last result: same"),
        ("status", "[generator] Last result: same"),
    ])
    assert loop.wait_done("gen-agent", "[generator] Last result: same") == "same"


def test_early_stop_reports_passes_from_completed_runs(origin, tmp_path, monkeypatch):
    _threshold_key(tmp_path, monkeypatch, 2)
    out, result = _verify_with_votes(origin, tmp_path, monkeypatch, [_vote(p2=False), _vote(), _vote()])
    assert out.startswith("REJECTED") and result["passed"] == 1  # criterion 1 passed its 1 completed run
    assert "1 of 2 judged criteria passed in all 1 completed run(s)" in result["criteria"][-1]["fail_note"]


def test_verifier_reference_data_has_facts_not_guidance():
    task = (REPO_ROOT / "agents/generator/task.md").read_text(encoding="utf-8")
    ref = verifier.reference_data(task)
    assert "## Reference figures" in ref and "## Case data" in ref and "Tallgrass" in ref
    assert "## Output requirements" not in ref and "## Lessons" not in ref and "## Challenge" not in ref


def test_verifier_prompt_includes_reference_data(origin, tmp_path, monkeypatch):
    seen = {}
    as_role(monkeypatch, tmp_path, "generator")
    generator.run_cycle()
    as_role(monkeypatch, tmp_path, "verifier")
    real = common.ask_json

    def spy(budget, system, prompt, mock_reply, **k):
        seen.setdefault("prompt", prompt)
        return real(budget, system, prompt, mock_reply, **k)
    monkeypatch.setattr(common, "ask_json", spy)
    verifier.run_cycle()
    p = seen["prompt"]
    assert p.index("ANSWER KEY") < p.index("REFERENCE CASE DATA") < p.index("DRAFT TO JUDGE")


@pytest.mark.parametrize("branch,path", [
    ("agent/generator", "data/vireon/decisions.csv"),
    ("agent/generator", "resources/atenos-brief.md"),
    ("agent/generator", "agents/generator/task.md"),
    ("agent/generator", "drafts/../data/vireon/x.csv"),
    ("agent/verifier", "drafts/agent-1.md"),
    ("agent/coach-1", "agents/generator/rulebook.md"),
    ("agent/coach-1", "data/vireon/srs_config.json"),
    ("main", "drafts/agent-1.md"),
])
def test_agents_cannot_write_read_only_files(branch, path):
    with pytest.raises(common.GitError):
        common.check_write_allowed(branch, [path])


def test_agents_can_write_their_own_files():
    common.check_write_allowed("agent/generator", ["drafts/agent-20261128T1.md"])
    common.check_write_allowed("agent/verifier", ["draft-results/draft-results.md"])
    common.check_write_allowed("agent/coach-20261128T1", ["agents/generator/prompt.md", "versions/README.md"])


def test_staged_extra_file_is_refused(origin, tmp_path, monkeypatch):
    as_role(monkeypatch, tmp_path, "generator")
    common.sync("generator")
    common.start_branch("agent/generator")
    (common.WORKDIR / "drafts").mkdir(exist_ok=True)
    (common.WORKDIR / "drafts/agent-x.md").write_text("x", encoding="utf-8")
    (common.WORKDIR / "versions/README.md").write_text("tampered", encoding="utf-8")
    common.git("add", "versions/README.md")  # something staged behind the agent's back
    with pytest.raises(common.GitError, match="read-only"):
        common.commit_and_push("agent/generator", ["drafts/agent-x.md"], "x")


def test_loop_skip_gen_uses_newest_draft_without_calling_gen(monkeypatch):
    from agents import loop
    started = []
    monkeypatch.setattr(loop, "newest_draft", lambda: None)
    monkeypatch.setattr(loop, "start_cycle", lambda a: started.append(a))
    out = loop.run(skip_gen=True)
    assert out["status"] == "GENERATOR_FAILED" and started == []


def test_coach_never_sees_answer_key_text(origin, tmp_path, monkeypatch):
    key = tmp_path / "answer_key.md"
    key.write_text("1. SECRET-CRITERION-ONE must hold.\n2. SECRET-CRITERION-TWO must hold.\n"
                   "3. Approval rule: approved only if at least 2 of criteria 1-2 pass.\n")
    monkeypatch.setattr(verifier, "ANSWER_KEY_PATH", key)
    out, _ = _verify_with_votes(origin, tmp_path, monkeypatch, [_vote(ev="DRAFT-QUOTE")] * 3)
    assert out.startswith("APPROVED")
    as_role(monkeypatch, tmp_path, "coach")
    seen = {}

    def spy(budget, system, prompt, mock_reply, **k):
        seen["text"] = system + prompt
        return mock_reply
    monkeypatch.setattr(common, "ask_json", spy)
    coach.run_cycle()
    assert "DRAFT-QUOTE" in seen["text"]
    assert "SECRET-CRITERION" not in seen["text"] and "Approval rule" not in seen["text"]


def test_prompt_md_is_under_600_words():
    words = len((REPO_ROOT / "agents/generator/prompt.md").read_text(encoding="utf-8").split())
    assert words < coach.MAX_PROMPT_WORDS, f"prompt.md has {words} words; it must stay under 600"


def test_coach_rejects_a_prompt_of_600_words_or_more(origin, tmp_path, monkeypatch):
    out, _ = _verify_with_votes(origin, tmp_path, monkeypatch, [_vote()] * 3)
    assert out.startswith("APPROVED")
    as_role(monkeypatch, tmp_path, "coach")
    long_prompt = "You are GeneratorAgent. " + "word " * 600
    monkeypatch.setattr(common, "ask_json", lambda *a, **k: {"new_prompt": long_prompt, "changes": ["x"], "rationale": "x"})
    out = coach.run_cycle()
    assert "must stay under 600" in out
    assert not [b for b in sh("git", "branch", "--list", "agent/coach-*", cwd=origin).split() if b != "*"]
