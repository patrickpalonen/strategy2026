---
name: agent-cycle
description: Run one full self-improving agent iteration on Maritime (gen-agent -> ver-agent -> coach-agent) and ask before merging a promotion. Use when the user types "gen-agent: run one cycle" or asks to run the agent loop / an agent iteration.
---

# One agent iteration: gen → ver → coach → merge (with permission)

The user typing "gen-agent: run one cycle" (or asking for one iteration) is the OK to spend up to the three cycle caps: gen $0.30 + ver $0.75 + coach $0.30. It is **not** permission to merge.

## 1. Run the chain
Run it in the background, since it can take up to about 50 minutes. You'll be notified when it exits:
- macOS: `.venv/bin/python -m agents.loop`
- Windows: `.venv\Scripts\python -m agents.loop`

Don't start it twice, and don't send `run one cycle` to any agent by hand while it runs. The script already checks that each step's output is on GitHub before it starts the next step.

## 2. Read the last line: `LOOP_RESULT: {...}`
| status | What to tell the user |
|---|---|
| `GENERATOR_FAILED` | gen-agent produced no usable draft. Quote `detail`. A cut-off reply usually means `AGENT_MAX_TOKENS` is too low. |
| `VERIFIER_FAILED` | ver-agent didn't leave a verdict for this draft. Quote `detail`, for example a spending-limit stop or a cut-off reply. After the cause is fixed, `python -m agents.loop --skip-gen` re-verifies the same draft without paying for a new one. |
| `REJECTED` | The draft failed. Give `passed`/`judged` (needs `min_pass`) and the failed criteria from `criteria`, and link `verdict_url`. That commit on GitHub is the failure record. Stop here. |
| `COACH_SKIPPED` / `COACH_FAILED` | The draft was approved, but there's no promotion. Quote `detail`. |
| `PROMOTION_PROPOSED` | Go to step 3. |
| `ERROR` | Quote `detail`. Usually Maritime's API timed out. Check each agent's `status` (free) before running anything again. |

## 3. Judge the promotion before asking
Read the `prompt_diff` and `version_entry` the script printed, and the verdict at `verdict_url`. Recommend merging only if all of these hold:
- The verdict is APPROVED with `passed` ≥ `min_pass` and no `problems`.
- The diff is small and targeted. It keeps the existing rules, adds at most two rules (each with a reason), stays under 600 words and raises the Version by 1.
- The new rules teach a pattern, not this draft's answer. They don't leak answer-key text or figures that are absent from `agents/generator/task.md`.
- Only `agents/generator/prompt.md` and `versions/README.md` change.

Summarize the verdict, what changed in the prompt and your recommendation. Then ask the user whether to merge, with AskUserQuestion or the wrap-up question. **Never merge without a clear yes from the user in chat.**

## 4. On a yes: merge
The local `gh` token can't merge pull requests, so merge with git. GitHub marks the PR as merged once its commit is on `main`.
```bash
git checkout main && git pull --rebase origin main
git merge --no-ff origin/agent/coach-<cycle> -m "Merge promotion <cycle>"
```
- If `versions/README.md` conflicts because `main` moved: keep both entries and renumber the coach's version so it stays newest. Exactly one entry is labelled **Current**, and every older entry gets its commit timestamp and hash (rule 14 in CLAUDE.md).
- Run `pytest` and push `main`. Never force-push.
- The next gen-agent cycle reads the new prompt from `main` automatically. No redeploy is needed.
