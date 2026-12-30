# Can a changing wetted area explain the timing and size of the current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-area-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing the effective wetted section did little to resolve the October current error. Even switching among all tested ratings every quarter left substantial disagreement.

## Question

Could an incorrect conversion of measured velocity into discharge account for the excess modeled transport and early tide?

## Method

Use the earlier November instrument relations without fitting new coefficients. Vary the stage dependence, stage clock and assumed section. Add measured discharge and the constant-area and speed-only alternatives.

Also let each sample take any value inside the widest rating interval. Test that favorable scenario alone and with an extra 0.03 metres per second of velocity uncertainty.

## Measured

Use the original paired Turner current clocks and the same October marker split. Evaluate signs, mean absolute discharge and phase of the 745-minute tide.

## Results

During the October rise, every fixed option gave 143 to 146 wrong signs in 278 quarters. The combined range still forced 90 disagreements. Even its largest possible average absolute flow was 50.34 cubic metres per second against 61.94 simulated.

All seven periods retained a timing discrepancy under the combined uncertainty test. The October lower bound was 24.6 minutes. The retreat had far fewer sign problems, with two conflicts forced by the widest range.

## Physics

A larger cross section in deeper water changes the amount moved by a given speed. A positive area alone cannot reverse a current.

## Prediction

The result identifies a remaining hydraulic or measurement-representation problem. It cannot identify which opening carries the flow.

## Decision

Do not rescale the meter series. Check the tidal response by frequency and verify passage around the island with measurements.

## Limitations

An effective velocity rating need not equal surveyed area. The interval permits mutually inconsistent changes over time. The assumed velocity allowance is illustrative.

## Reproduction

Run review_velocity.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · The full envelope failed to reconcile direction, timing and gross discharge on the rise.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-area-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-area-20261230.json)
