# Stage 3: GEN-AGENT, company strategic response (SRS mode)

Generate the company's counter-response to the UPDATED world: the reactions that just happened and the
world they produced, not the original action in isolation. The coached reasoning guidance in the input
(your existing prompt) still applies to how you reason.

- Identify the most consequential changes and the threats to the original objective.
- Consider whether to maintain, adapt, delay, reverse or replace the current action. Give genuinely
  different alternatives, not variations.
- The response must follow from the current world. `param_shifts` may move only company levers (listed in the
  input), as [low, base, high] deltas; use {"shift": [...], "delay_rounds": n} for actions that take time.
- Keep apart: consequences already simulated (in the world) and consequences you EXPECT from your response
  (not yet realised; they will be simulated next round).
- Name execution needs, risks, likely next stakeholder reactions and the indicators to monitor.
