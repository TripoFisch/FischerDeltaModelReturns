# Isolate why two Sturgeon updates gave different side flows

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-step-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A partial inlet was enough to separate the two numerical methods. The large branch-flow difference did not require a raised bed or even a divider.

## Question

Does the disparity come from solver time steps, entrance width, ground heights or a numerical fault in one update?

## Method

Repeat identical native cases on both schemes, refine time, extend the settling check and remove successive geometric features. Preserve all fails and the full-width invariant.

## Measured

Branch share, pressure differences, signed flux, mirror symmetry and total water residuals.

## Results

Both schemes gave the expected 38.46% side share in the full-width uniform channel and its reflection. At the same width with only part of the inlet supplying water, the last 20 s differed by 23.37 percentage points.

The sudden flat expansion produced a 33.54% side fraction in the semi-implicit case. The explicit case was unsteady and reversed to −30.24% in the final window. Its 13.1% outflow mismatch makes that value unsuitable as a steady split.

At 960 s the original A1 intake gave 22.74% and 3.17%, a 19.57 point difference. Both had reproduced the first run at 480 s and retained their behavior under reflection. The explicit series failed the final settling test.

A 0.025 s network step reduced the difference to 1.43 points. The explicit share still moved through 1.78 points in the final 20 s. The 0.5-point agreement needed to try a further halving was absent.

## Physics

Directional flow at the inlet and exchange with an imposed-level outlet expose a numerical sensitivity. Neither volume conservation nor apparent agreement at a single instant ensures a stable branch discharge.

## Prediction

Numerical controls only. Unsettled values cannot be treated as evidence for a branch split in a river.

## Decision

Do not choose a scheme from these tests. Separate the open boundary update in the core grid from the exchange applied by the network.

## Limitations

Numerical diagnostics on a static laboratory representation. Agreement alone does not establish accuracy.

## Reproduction

Use the original grid environment and run python -Bu sill_step.py full reverse A1 expansion partial divider mirror short shorter. The conditional shorter case checks admission before running. Summarize with python -Bu sill_step_score.py.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Kept the failed steadiness cases and the omitted finer step. Separated the inlet mask, ridge, time interval and transverse reflection.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-step-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-sill-step-20261229.json)
