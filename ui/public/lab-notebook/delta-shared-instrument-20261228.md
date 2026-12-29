# Does a calibration change affect the starting water and the report together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-shared-instrument-20261228.html) · Delta salinity · 2026-12-28 · completed

Recomputing both the stored salt and the station estimate left the two prior point methods eligible.

## Question

Earlier point-only stresses held the physical solver fixed. An instrument can also influence the guarded reference initialization. Does propagating the same calibration change through both calculations reverse the finding?

## Method

Use the exact 68 reference replays from delta-ec-sensitivity. Verify hashes and restore their archived time axes. Apply the same channel's 3 percent change to the measurement mean and standard deviation used by both surviving reporting laws. Compare each paired estimate with its own perturbed reference. Keep observed targets, comparison times and hold unchanged. Require exact equality on all eight excluded series.

## Measured

Apply delta-renewal-uncertainty to both original survivors. Withdraw any estimate that fails. This does not certify a physical restart and no operational change follows.

## Results

Each method passed the 68 paired channel calibration changes. Largest increases were 3.89% for displacement and 4.02% for retained water.

The physical reference used 39 changed runs and 369 identical starting states across 408 date and input combinations. Excluded station predictions stayed equal to the corresponding physical control.

## Physics

Paired input changes represent one possible field calibration shift. Other instruments and target values stayed fixed.

## Prediction

The estimate survived this uncertainty test on development dates.

## Decision

Keep both as optional local estimates. Prefer the directly tracked surviving water for interpretation.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep both as optional local estimates. Prefer the directly tracked surviving water for interpretation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-shared-instrument-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-shared-instrument-20261228.json)
