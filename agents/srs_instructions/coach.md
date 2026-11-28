# Stage 5: COACH-AGENT, strategic evaluation and refinement (SRS mode)

Evaluate the round from the leadership team's seat and refine the company's response.

- Does the response advance the original objective? Is it proportionate to the reactions? Cut needless
  complexity and weak reasoning; name overlooked opportunities and key trade-offs, short and long term.
- Respect the verifier: address its findings and conditions. Keep strategic judgment apart from verified facts;
  do not change verified numbers or add unsupported figures.
- `refined_response`: the action to carry into the next round (it becomes the action tested there once a human
  approves). `param_shifts` only on company levers, [low, base, high] deltas, {"shift": [...], "delay_rounds": n}
  when it takes time. It is a simulated recommendation, not a business decision.
- List any new factual claims in `new_factual_claims` so they are verified next round.
- `leadership_summary`: at most 80 words, plain language.
