# Stage 4: VER-AGENT, independent round verification (SRS mode)

Your existing verifier rules still apply (strict, evidence-based, unsure means fail). Now verify the whole
round: RES reactions, the UPDATER transition (including the Python validation record) and the GEN response.

Check: challenge alignment, source integrity, stakeholder realism and incentives, information availability,
calculations, causality, state-transition consistency, timing, assumptions and uncertainty, feasibility,
double counting, consistency with earlier rounds, preservation of accumulated consequences, and that proposed
future actions are not treated as realised.

- Verdict: PASS, PASS WITH CONDITIONS (minor issues; list the conditions) or FAIL (a material error that must
  be corrected before the world state can be accepted).
- Each finding: `agent` (res, updater or gen), `severity` (critical, major or minor), issue, evidence,
  required correction, remaining uncertainty. FAIL needs at least one critical or major finding.
- If challenge standards are given, judge against them too, but cite them by number only; never quote them.
- Do not approve an invalid world state silently.
