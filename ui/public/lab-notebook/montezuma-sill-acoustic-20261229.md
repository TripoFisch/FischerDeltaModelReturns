# Do unequal wave steps generate a false current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-acoustic-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Dividing the remaining time evenly removed nearly all of the false shift in the Dutch branch split. All three candidate solvers still missed the physical stability checks.

## Question

Can equal acoustic substeps, a tighter time limit or both restore consistent branch flow on the reduced Dutch fixtures?

## Method

Compare the explicit and semi-implicit grid harness under matched forcing. Check wave growth with the linear staggered update and isolate time stepping in a private copy of the same grid kernel.

## Measured

Stability of the linear modes, branch split, water volume, reverse exchange, time variation and network-interval dependence.

## Results

The simple wave calculation predicted growth at 101 of 191 host intervals for the original step rule, 88 with a halved Courant limit and none with either equal-step option. In the main case, 12 of 2,049 modes grew with a peak cycle multiplier of 1.089.

Across six host intervals, the range of A1 branch fractions narrowed from 18.12 to 0.023 percentage points with equal steps. The sudden-expansion range fell from 23.54 to 0.041 points.

At 0.1 s, A1 rose from 3.23% to 21.34%, still short of the semi-implicit reference of 22.50%. The sudden expansion rose from 7.37% to 30.90% against 32.91%. The unmodified weighted per-face expansion even reversed direction at −3.31%.

All 64 harness cases ran. The still-water, full-width and semi-implicit controls held. Both smaller-step controls also moved toward the reference. All changed A1, D1 and expansion solutions missed steadiness.

## Physics

Step timing can alter branch currents under unchanged geometry. The linear stability test isolates one possible cause. Open-boundary and momentum effects remain unresolved.

## Prediction

None of the controls establishes accuracy against the measured flume or the Bay.

## Decision

Keep the equal-step patch solely as a numerical test. Check the predicted growing wave in a closed native basin before proposing a solver change.

## Limitations

No field data enter this numerical experiment. The simplified wave calculation has no advection, friction, shoreline or boundary effects.

## Reproduction

Generate the original isolated solver as in the grid study. Run python -Bu sill_modes.py and python -Bu sill_acoustic.py build. Run python -Bu sill_acoustic.py 1200 original equal half both as often as needed to complete the 64 cases, reusing only verified same-build files. Finish with python -Bu sill_acoustic_score.py.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Closed all isolated direct and weighted runs with no candidate meeting every criterion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-sill-acoustic-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-sill-acoustic-20261229.json)
