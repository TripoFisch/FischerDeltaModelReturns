# Are the top and bottom salt signals actually interchangeable?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/west-ec-observation-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The bank representation reproduced very little of the observed contrast between upper and lower water.

## Question

Can neighboring water layers differ by more than the model ranking gap?

## Method

Use the six predeclared Emmaton days and their observed top and bottom reports. Compare daily range, mean and signs against the previous six-stream bank model. Inspect bulk versus upper and lower bank contrasts on those same local days without adjusting levels. Keep readings that are missing or unsupported separate. No attempt to generate bottom observations by interpolation.

## Measured

Retain the accounting of upper and lower water only as a test of physical support. Require the model to recover observed ordering on most daily means and range contrasts and a median absolute contrast ratio between 0.5 and 2 to call it explanatory. Do not apply flags or change the sampling layer in the score.

## Results

On the six matched daylight days, the median modeled magnitude was 2.27% of the observed mean difference and 1.70% of the range difference.

Under standard time those fractions were 2.41% and 1.92%. None of these ratios reached one half.

## Physics

A section average can be a poor surrogate for a sensor on one bank.

## Prediction

The discrepancy remains even with a modeled vertical profile.

## Decision

Keep the two depths in the diagnostics. Do not change the benchmark to whichever layer scores better.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the two depths in the diagnostics. Do not change the benchmark to whichever layer scores better.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/west-ec-observation-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/west-ec-observation-20261228.json)
