# How much water would a learned shoreline require?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-budget-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Interpreting the visible edge as the bed would remove several million cubic metres of accessible storage.

## Question

Could a stage threshold learned from visible water be a conservative replacement for the connected flood shelf?

## Method

Hold out each whole optical winter before 2020. Build only from its other pre-2020 winters. Preserve every mapped channel cell, barrier and cell outside the selected flat shelf. Use the zero-penalty threshold solution from earlier optical fits, with no new post-2019 scene in the test. Re-evaluate every possible four-face connection from the channel on each new surface.

Compare three hypotheses against the original connected elevation input. First assign the observed optical thresholds to eligible shelf cells as if they measured true elevations. Next centre these thresholds on the original eligible mean elevation, preserving total displacement in the absence of barriers and sills. Finally bound each departure from nominal by 0.12 m and solve for a mean-preserving offset under that bound. This third case is deliberately conservative, not a survey uncertainty model.

Use the previous reversible storage curve, which counts only water above the lowest connecting saddle. Score at the observed level, and independently at the exact original connected volume at that level, solving for stage in each alternative. This volume is a control, not a measurement. Report the error in implied gauge height, required water change, broad high-water storage, contact pathways outside the modified region, monotonicity and numerical mass closure. Test reversibility, symmetry, clipping, tie cases and improper inputs.

## Measured

Require numerical balance within 1e-5 cubic metres and no change of source footprint or unreachable cells. To consider hydraulic transfer require both optical scores better than the unmodified map and the 300 m switch in each forcing mode, no loss above 100 cubic metres per second, every inferred stage within 0.12 m, and conserved total volume at a common high stage exceeding every saddle. Report per-winter and per-flow failures.

An observational link surviving without arbitrary new water is evidence to seek a bed survey, not permission to alter the hydraulic model.

## Results

The experiment changed 2,890,300 square metres of the flat shelf around fixed channel and barrier cells. Reversible storage balance closed within 0.00001 cubic metres.

The optical bed hypothesis removed 4.60 to 4.80 million cubic metres at high water. Mean centering before routing still lost 1.06 to 1.43 million. Even a bounded 12 cm change lost about 167,000 to 249,000.

The unconstrained alternative made 21,721 primary errors at the supplied stage, but 28,509 with the original volume, worse than the earlier switch at 24,739.

The implied stage change reached 1.55 m in positive-volume cases. Nineteen original budgets were dry and their returned minimum elevations must not be treated as measured water levels.

## Physics

Preserving a mean elevation does not preserve connected storage because the threshold on a path can change as well.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Reject all three bed replacements. Keep volume and visible water as separate checks, and inspect dry budgets using field sections.

## Limitations

Visible water can indicate vegetation, local surface wetness or managed areas. The conditional storage curve does not include trapped water, travel time, dynamic flow or exchange below the connection elevation.

The original water budget is a control computed from the same terrain. Dry-state inversion returns a minimum elevation by convention. Only positive-volume stages have unique inverse levels.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:45:37.464433+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-budget-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-budget-20261230.json)
