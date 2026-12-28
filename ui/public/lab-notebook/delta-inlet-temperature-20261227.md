# How well do we know the water temperature entering the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-inlet-temperature-20261227.html) · Biological sidecar and ecological modifiers · 2026-12-27 · completed

The six inputs averaged 1.145 °C absolute error with cycles against 1.148 for the 25-hour mean and 0.816 for the last reading.

## Question

How close are the six configured temperature inputs to later measurements over the same historical forecast?

## Method

Take all six temperature.water entries in the local Bay dsm2.toml. Compare the runner's carried_on 25-hour mean and last measurement with a bounded M2 plus solar cycle on each observed station. Fit an intercept, linear trend and these two cycles over the previous 168 hours, retain only the cycles on top of the existing 25-hour hold. Freeze inputs at issue.

## Measured

Report coverage, station-level °C errors and signed bias on actual clocks. Summarize MAE and RMS with equal weight per site. Compare lead days 1–2, 3–5, 6–10, 11–14. Never count interpolated readings as later truth.

## Results

The six inputs averaged 1.145 °C absolute error with cycles against 1.148 for the 25-hour mean and 0.816 for the last reading.

There were 5,653 matching temperatures. At the Mokelumne input the original estimate missed by 1.59 °C.

## Physics

Starting too warm concealed much of the changing temperature pattern.

## Prediction

Tidal and solar terms alone failed to beat holding the last reading.

## Decision

Test a start anchored at the latest reading.

## Limitations

Only one historical event, with revised observations, overlapping starts and no matched competing forecast. Availability by issue time is unverified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Test a start anchored at the latest reading.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-inlet-temperature-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-inlet-temperature-20261227.json)
