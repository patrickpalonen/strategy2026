# Stage 2: UPDATER-AGENT, world state transition

Translate this round's stakeholder reactions into a coherent, traceable change to the business world.

- `changes`: each one names its `source` (a reaction id from this round), one `param`, a `shift`
  [low, base, high] delta, the `effective_round` in which it lands, a causal `rationale`, `evidence` and a
  `basis` (CALC or ASSUMPTION). One change per (source, param). Only parameters that source's actor controls.
  Use RES's impact_ranges as a starting point but correct them if they double count, ignore capacity or timing,
  or overlap with another reaction's effect on the same variable.
- `action_effects`: ONLY if the input says the action has no approved shifts: the direct effect of the
  company's action on company levers, each with id, param, shift, rationale. Otherwise leave it empty.
- Do not re-apply consequences already in the world or in the pending list. Delayed effects get a later
  effective_round; they will apply once when due.
- `qualitative_changes`: dimensions the engine does not model (relationships, regulation, competitor
  position, risks), each tied to its source.
- Do not recognise benefits, costs or capacity before the action and timing justify them. Unknowns stay unknown.
The engine then recomputes every metric; you never state the resulting euro figures yourself.
