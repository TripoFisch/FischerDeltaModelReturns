# Does running one tidal forecast alter a saved restart?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/restart-branch-isolation-20261228.html) · Delta salinity · 2026-12-28 · completed

The original restart shared a salt store and flow-split counters across forecasts. Both children now reproduce an independent run exactly.

## Question

Can a second simulation inherit the tidal storage or split activity of a different branch through a shared snapshot?

## Method

Create a snapshot with a reversing-flow pocket and a junction split. Advance two children in sequence and also from independent copies of the same initial state. Check stored edge concentrations, transported tracer, flow-split counters, source state and geometry. Repeat on an archived post-start marsh state for a 25-hour cycle if supported. Use a fresh start for each scientific trial.

## Measured

Retain a minimal isolation repair locally only if a sharing failure is reproduced first. Require the parent and unused siblings to stay unchanged and each branch to match an independent run with identical water. Require existing solver, snapshot and neighboring region tests to stay green. No change to public release.

## Results

In the small loop a second run differed by 18.33 µS/cm. The original split counter incorrectly advanced a second when only the child ran.

On the November 19 restart, one child shifted the saved edge by 347.29 µS/cm. The repeated run differed by 77.82 in a channel cell, 0.066 at First Mallard and 0.925 at Second. All of those differences dropped to zero with the repair.

Both new regression tests failed with the old implementation. The expanded Python suite passed with the repairs.

## Physics

A copied transport state referenced mutable water-edge concentrations and a shared counter object. Copying that storage and the two activity counters leaves the network geometry shared.

## Prediction

Forecast order can no longer change the checked concentrations. The first run matched before and after. This is a repeatability check.

## Decision

Keep independent branch storage and activity counters in the local solver. Nothing was deployed.

## Limitations

The result applies when an initialized state is reused. It cannot establish that any particular published forecast was affected.

The field check uses one archived 25-hour period. It measures numerical reproducibility and does not compare the forecast with observations.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_tidal_flux_20261228. The reports can be checked from the archived arrays with Python, NumPy and pytest. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Keep independent branch storage and activity counters in the local solver.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/restart-branch-isolation-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/restart-branch-isolation-20261228.json)
