# Coordination board: Veikka & Patrick

This board is the single source of truth for the timeline, our decisions and who does what. It's maintained by Patrick's PM session (`pp`). Veikka: add your notes in `drafts/vk-*.md` or tell Patrick, and they'll be merged in here.

**All times are EET (Helsinki).** Submission is **Sun 29 Nov 15:00 (strict, no late entries)**. Judging is right after: a 5–10 min demo and discussion with partners.

## Timeline and internal deadlines

| When | Milestone | Done? |
|---|---|---|
| Sat 10:00 | Opening ceremony: challenges revealed | done |
| Sat 11:00 | **Challenge picked** ([workflows/analyse-challenge.md](../workflows/analyse-challenge.md)). The platform allows picks until 18:00; we decide early | |
| Sat 13:00 | MVP scope agreed, `core/contract.py` shape fixed (after lunch 13:00–14:00) | |
| Sat 18:00 | End-to-end demo runs on mocks (`USE_MOCK=1`). Challenge pick confirmed on the platform | |
| Sat 21:00 | Runs on real data/LLM; write-up draft exists | |
| Sun 10:00 | **Feature freeze**: only fixes and polish after this | |
| Sun 12:00 | Write-up, pitch and demo script final ([templates/submission-checklist.md](../templates/submission-checklist.md)) | |
| Sun 14:30 | **Submitted** on the platform (30 min buffer) | |
| Sun 15:10 | Judging demos | |

**Sync rhythm:** a 5-minute check-in at each internal deadline. Update the board and log the decisions made.

## Default split

| Area | Owner |
|---|---|
| Core: data, LLM pipeline, prompts (Workstream A) | Patrick (`pp`) |
| Strategic analysis, business case, PM board | Patrick (`pp`) |
| UI, demo flow (Workstream B) | Veikka (`vk`) |
| Pitch visuals, cover screenshot | Veikka (`vk`) |
| Write-up on the platform | Patrick drafts, Veikka reviews |

## Decision log

E = validated evidence, A = assumption (rule 9).

| # | When | Decision | Options considered | Rationale | Owner | E/A |
|---|---|---|---|---|---|---|
| D1 | Sat 09:30 | The coordination board lives in the repo (`drafts/pp-coordination.md`) | Repo markdown / Claude Doc / both | Versioned with the code, and both Claude sessions can read it | pp | E |
| D2 | Sat 09:30 | Minimal kit before the reveal: board, challenge-analysis workflow, submission checklist | Minimal kit / board only | Ready to score the challenges the moment they're revealed; no code, so the infra stays unchanged | pp | E |
| D3 | Sat 10:50 | **Main challenge: Atenos** (strategic response simulation). Maritime only as an add-on if it costs < 2h after the demo works | Atenos 21 / Viran 18 / Maritime 14 ([pp-challenge-analysis.md](pp-challenge-analysis.md)) | Best stack fit and lowest demo risk; Vireon data provided; already picked on the platform. Viran needs real backtested proof by Sunday | pp (vk to confirm) | E (scores partly A) |
| D4 | Sat 11:20 | **Demo move: the €6M Southeast Asia spearhead proposal**, coupled with the open US tariff response; 3 alternatives, 6 actors, 3 rounds, with a surprise tariff deal in round 3 | SEA spearhead / US tariff response alone / both | The open decision in the case; the data hides an incentive plan that contradicts it, a Brno tripwire that has already fired, and slipping US renewals, all of which a multi-round simulation can surface ([pp-vireon-findings.md](pp-vireon-findings.md)) | pp (vk to confirm) | E (findings), A (framing) |

## Task board

Status: todo / doing / blocked / done.

| Task | Owner | Stream | Status | Due |
|---|---|---|---|---|
| Fetch the challenge briefs and save them to `resources/<partner>-brief.md` | pp | strategy | done | Sat 10:15 |
| Score the challenges and pick one (+ ≤1 backup) | pp + vk | strategy | doing (pp proposes Atenos, vk to confirm) | Sat 11:00 |
| Read Vireon case PDF + mock-data README, choose 1–2 demo moves ([pp-vireon-findings.md](pp-vireon-findings.md)) | pp | strategy | done | Sat 12:30 |
| Pick the challenge on the platform team page | pp | strategy | done (Atenos is picked) | Sat 18:00 |
| OpenRouter credit ($30, team key): wait for organiser approval, then paste it into each person's local `.env` (never commit it) | pp | A | blocked (pending approval) | when approved |
| Define the MVP scope and `contract.py` shape | pp + vk | A/B | todo | Sat 13:00 |
| Fill in the write-up (name, tagline, story, cover, links) | pp (vk reviews) | strategy | todo | Sun 12:00 |
| Book a demo slot if the organisers publish slots | pp | strategy | todo | when published |

## Open questions / risks

- The OpenRouter key is still pending. Until it's approved, build on mocks (`USE_MOCK=1`).
- Windows setup (Veikka) isn't verified yet (see v1.05). Veikka should run `pytest` early on Sat.
