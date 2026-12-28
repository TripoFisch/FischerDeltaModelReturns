# Sacramento routing: local gains do not close the upper water budget

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-causal-river-routing.html) · River budgets and transport · 2026-12-04 · completed

Conservative storage and independently fitted section relations improved some local Verona-to-Freeport errors on development events. They worsened the full-route storm and November comparisons. Large unresolved upper water-budget residuals and missing forcing prevent promotion.

## Question

Can section-derived travel and conservative storage explain the Sacramento timing errors without using the target's future discharge?

## Method

Retrospective notebook write-up of a run with its own frozen plan and pre-score declaration. April and November 2026 events had already been examined and are development cases, not untouched holdouts.

Compare persistence, the existing anchored wave rule with zero and central tributary transit, absolute upstream translation, and coupled storage on identical observation timestamps.

Fit area-flow relations to pre-April channel measurements. Derive travel/storage scales from the area derivative and upstream reference flow, without fitting target hydrographs.

Separate the full Wilkins-through route from a local experiment supplied with observed Verona flow. All future boundary flows are observed inputs, so this is a conditional hindcast.

Integrate coupled reservoirs and their flux integrals simultaneously. The same integrated water volume leaves one stage and enters the next. Missing forcing ends a block and triggers the declared warmup.

## Measured

RMSE, MAE, bias, NSE, signed covered volume and available common hours at Verona, through-Freeport and local Freeport.

Observed expanded boundary budgets, separately from model forecast errors.

Stage and exterior numerical water-balance residuals; a halved-timestep comparison; peak and recession eligibility.

## Results

Local Freeport RMSE falls from 92.46 to 85.24 m³/s for the April pulse, 65.66 to 39.25 for the April storm, and 104.93 to 94.17 for November, comparing existing zero transit with new absolute storage.

Through-Freeport RMSE changes from 75.62 to 73.49 m³/s for the pulse, but worsens from 71.00 to 108.69 for the storm and 108.33 to 122.25 in November.

Storage alone adds only 1.40, 0.45 and 0.32 m³/s of local RMSE reduction beyond new translation; local April MAE and negative bias worsen. Geometry, timing and removal of the constant offset change together in the broader comparison.

The expanded November upper observed budget remains −87.69 m³/s over 246 covered hours; lower and exterior residuals are +6.82 and −80.87 m³/s. They do not identify a missing source or diversion.

Only 32–57% of through-route windows survive source gaps and prescribed initialization exclusions. All peak/recession timing checks remain gapped or censored.

Maximum exterior numerical interval residual is below 7.4e-9 m³. Halving the time step changes discharge by at most 0.119 m³/s, far below the observed errors. All 45 score rows were independently audited.

## Physics

Exact shared interface fluxes repair numerical conservation, but numerical closure does not close the observed river budget. Sparse sections and an area-flow relation cannot substitute for floodplain, bank or backwater storage.

## Prediction

There is a useful local development signal, but no general upper-route improvement or valid travel-time test. Observed upstream forcing and reused events do not establish issued forecast skill or Shasta-to-Delta performance.

## Decision

Retain the conservative integration and all regression cases. Do not promote the routing candidate. Resolve boundary accounting and test new continuous events before changing operational travel rules.

## Limitations

The lower Feather uses a Gridley 1987–1998 section proxy; November 2026 line geography postdates April.

Freeport's area-flow fit is weak, with R² about 0.52, and does not resolve tidal backwater.

Budgets and error comparisons use different support and must not be subtracted to assign a missing flow.

The tested boundary starts at Wilkins, not Shasta or Keswick.

## Reproduction

Use tools/validation/river_causal/plan.json with the frozen April and November source closure and the tested native environment.

The compact receipt preserves all nine target/window comparisons, masks, budgets, convergence and hashes; raw arrays remain in the interface-river-20261204a compute archive.

## Record history

- 2026-12-04 · Retrospective notebook entry; preserves the original pre-score plan and its recorded numerical-integration amendment rather than inventing a new preregistration.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-causal-river-routing.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-causal-river-routing.json)
