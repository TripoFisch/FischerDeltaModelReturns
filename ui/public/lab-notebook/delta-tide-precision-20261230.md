# Does saving the same tide on two dates change the currents?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-precision-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Preserving channel areas and external water transfers made tracks independent of the daily file boundary.

## Question

Does saving the same tide on two dates change the currents?

## Method

Compare area alone, external flows alone, and both at single precision with the current scaled daily values.

## Measured

Compare five-minute solver output with reduced time histories on three previously checked development starts.

## Results

Changing only area restored exact agreement at 83 of 90 checkpoints. Changing only junction quantities matched 24. Preserving both matched all 90 and every decoded field across layouts.

Across the three quarter-hour cases, original rounding erased 795, 795 and 1,087 nonzero external values. All survived at 32 bits. Area rounding alone changed computed speed by as much as 0.0092 m/s.

Four small-channel tests failed before the change and passed afterwards. All 42 files from the installed writer matched the precision control. The wider suite passed 525 tests. Compressed quarter-hour water files in the test grew from about 283 to 343 kB.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Keep 32-bit areas and external transfers in the solver transport writer. Keep the existing file specification and clock.

## Limitations

The byte comparison excludes water quality and disconnected dry grids. Existing archives retain their earlier precision. Other writers need their own checks.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to check the summaries or repeat the encoded transfers and native releases using the three verified water histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Keep 32-bit areas and external transfers in the solver transport writer. Keep the existing file specification and clock.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-precision-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-precision-20261230.json)
