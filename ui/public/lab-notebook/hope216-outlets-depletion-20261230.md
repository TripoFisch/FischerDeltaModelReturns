# Does the late, nearly dry image hide when drainage slowed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-depletion-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A near-dry final image cannot identify the preceding rate as a steady decline lasting all the way to that image.

## Question

Would a loss capped by water still available remove the failure of linear interpolation after 6 April?

## Method

Use only the previously opened 21 March, 6 April, 22 April and 8 May records, 1985 dry masks and survey geometry from the earlier comparisons. Begin with the independent two-date QA estimates from 21 March to 6 April, on each training half. Advance without initialization on 22 April. Contrast a constant capacity limited to remaining water, the separate fixed engineering scale, loss proportional to remaining volume, and loss proportional to mapped wet area. Give both proportional alternatives the same initial removal as the preceding pair. Compare both 22 April and 8 May on the other spatial half. Freeze all states before evaluating any target errors.

For a separate interpolation only, use the terminal volume implied by the 8 May image as a hypothetical persistent floor. Compare the smallest constant capacity to reach that floor on the image date with the earlier net rate capped when the floor is reached. For a common 6 April initial condition, compute the indicated minimum duration at the earlier rate and how soon any cap could become binding. A final image of a floor imposes only a lower bound on capacity over the full period. A small fitted endpoint is not proof that the tract was fully dry.

Verify nonnegative mass, elapsed time consistency, analytic proportional-volume and proportional-area solutions and a synthetic flat case. Require fewer 22 April mismatches than a straight volume line without additional 8 May errors. Report later measured forcing or observations separately from all prior-only trajectory predictions. Do not date an actual historical pump shutdown.

## Measured

Show whether 22 April needs declining loss before the late photograph, the limits of a single surface at low water and whether alternate terminal laws survive both targets.

## Results

The 6 April estimates and the 8 May residual would require at least 5.58–5.59 m³/s if a constant removal could stop at that floor. The two preceding net rates would instead reach it after 19.7–21.0 days, while the image arrives after 32 days.

From the same 6 April start, an earlier-only rate capped by remaining water gives 1,418 errors on 22 April and 32 on 8 May. The straight line to the terminal estimate gives 6,558 and 56. Imposing the May residual as a hypothetical floor gives 1,418 and 56.

Starting with identical loss, proportional withdrawal by current area gives 4,066 then 2,989 errors and by volume gives 5,712 then 5,786. A fixed comparison capped by available water gives 1,376 then 32.

## Physics

The exact surface-area law produces linear elevation decline. A water-limited constant sink can cease earlier and leave the same final floor. A late image alone cannot locate that time.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Keep explicit storage limits in the diagnostic budgets. Do not infer a shutdown time, choose a specific pump rate or transfer the fitted residual into production.

## Limitations

An unmeasured stop, separate ponds, sensor ambiguity, infiltration, evaporation and renewed supply can all affect the terminal slope. The actual 8 May volume, earliest dry time and operational schedule remain unknown.

The two spatial halves imply about 165,000 m³ and 313 m³ of terminal storage. Neither small residual is a direct inventory of isolated ponds.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:52:43.321400+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-depletion-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-depletion-20261230.json)
