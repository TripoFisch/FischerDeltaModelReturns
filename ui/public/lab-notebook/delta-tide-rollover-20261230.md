# Does the daily file boundary alter the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-rollover-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A change of file boundary changed the reported tracks even when the physical tide was identical.

## Question

Does the daily file boundary alter the tide?

## Method

Move the same thirteen hours of currents across a file boundary and compare the original trajectories in both directions.

## Measured

Compare five-minute solver output with reduced time histories on three previously checked development starts.

## Results

All nine original comparisons failed exact endpoint equality. Only 24 of the 90 individual checkpoints matched, including both directions.

Translating the entire window by seven hours kept every relative time the same but changed the range of values stored in each file.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Isolate rounding in each field before treating the timing result as a reliable comparison.

## Limitations

Only the first random seed is needed to expose this deterministic failure. The shift is a software test and does not represent a different tide.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to check the summaries or repeat the encoded transfers and native releases using the three verified water histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Isolate rounding in each field before treating the timing result as a reliable comparison.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-rollover-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-rollover-20261230.json)
