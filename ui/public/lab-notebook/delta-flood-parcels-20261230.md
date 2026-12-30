# How long should a tracer stay in a shallow pool?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-parcels-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A fast pool could empty every tracer particle in one step while a line of pools held them too long. Sampling departure times and using the remaining time in the next pool corrected both errors.

## Question

How long should a tracer stay in a shallow pool?

## Method

Test mixed reservoirs and chains against known residence distributions, changing water volumes and three alternatives to one exit per step.

## Measured

Compare retained and released particle shares, time resolution and conservation.

## Results

The original calculation missed 121 of 189 controlled distributions. Changing only the exit probability left 79 failures. Sampling the time of exit and continuing through successive pools left 21 failures, all with changing volumes.

Using the storage change during each move passed all 189 cases. No final share missed its analytic target by more than 0.95 percentage points. Three fixed seeds and 20,000 particles per case gave reproducible counts.

Two day-file regressions failed before the change and passed afterward. The engine passed 119 tests, with 11 format and one WebAssembly wrapper test. The new native binding passed 520 broader Python tests.

## Physics

A completely mixed pool loses a share proportional to what remains. Integrating the outward flow divided by changing storage gives a departure time. A particle can then use the rest of the step in the next pool or channel.

## Prediction

This checks the assumed mixing law against exact solutions. Field residence times still need verification.

## Decision

Keep the residence-time update locally for the shared particle engine. Rebuild the browser module for release. Leave the hydraulic and dissolved transport calculations unchanged.

## Limitations

Flow is held at its midpoint value during a move, and volume is treated as linear. The engine bounds motion to 64 moves per step with at most eight channel moves. A closed or nearly empty rapid loop, an unrecorded reversal, or incomplete mixing may need a different model.

## Reproduction

Use the guide to check the frozen results or compile the paired variants on the same synthetic cases.

## Record history

- 2026-12-30 · Registered before the comparisons.
- 2026-12-30 · Keep the residence-time update locally for the shared particle engine. Rebuild the browser module for release. Leave the hydraulic and dissolved transport calculations unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-parcels-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-parcels-20261230.json)
