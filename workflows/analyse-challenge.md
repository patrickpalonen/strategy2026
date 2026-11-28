# Workflow: analyse the challenges and pick one

**Input:** the challenge briefs (prompthack MCP `list_challenges`, or the event site after the 10:00 reveal).
**Output:** `drafts/<initials>-challenge-analysis.md`, plus a decision entry in [drafts/pp-coordination.md](../drafts/pp-coordination.md).
**Timebox:** 45 minutes (decide by Sat 11:00).

## Steps

1. **Save each brief** verbatim to `resources/<partner>-brief.md`. Include the sponsor, prize, any data/API provided, how to submit, and the judging criteria.
2. **Score each challenge from 1 to 5** on the criteria below. Note E (evidence from the brief) or A (assumption) next to each score.

   | Criterion | Question |
   |---|---|
   | Stack fit | Can Streamlit + an LLM + a small dataset solve it? |
   | Data | Is data or an API provided, or easy to get legally? |
   | Demo-able in ~24h | Can we show it working end to end by Sat 18:00 on mocks? |
   | Measurable value | Can we put a number on the business impact (time, €, risk)? |
   | Partner appeal | Does it match what the partner and judges care about? Prize size? |

3. **Pick the top total**, with at most one backup. If two are tied, take the one with the better Demo-able score.
4. **Write a one-screen brief for the pick:**
   - Problem: who has it and why it matters (1–2 sentences)
   - User: who uses our tool
   - Value metric: the number we'll show
   - MVP scope: input → what the AI does → output. List what's explicitly out of scope.
   - Data source(s) and the key assumptions
5. **Log the decision** in the coordination board (D-number, options, rationale, E/A) and update the task board.
6. Tell your teammate; the next step is fixing the shape of `core/contract.py` together.
