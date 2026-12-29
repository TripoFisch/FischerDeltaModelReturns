# Can the parcel footprint be computed without fitting the channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-parcel-kernel-20261228.html) · Delta salinity · 2026-12-28 · completed

Independent parcel tracking verified the efficient channel calculation.

## Question

An average over surviving displacements uses a 25-hour hydraulic history and a sensor coordinate. Is it equivalent to a brute-force reconstruction, including multiple reversals and moving banks?

## Method

Compare an independent time-step integration of every release against the localization script on all six starts, all supplied locations with nonzero supported signals and synthetic reversals. Remove exiting samples on first exit. Check sparse and no-flow cases, unknown position, mirrored orientation and response bounds. Only the surviving displacement kernel is studied here. No change to loading or choice of signal.

## Measured

Require maximum absolute weight difference below 1e-9 on the benchmark, bounded support, and no spurious gain from a returning label. A verification cannot overrule any failed predictive test. Keep a reusable operator as research code only if it agrees.

## Results

The test covered 145 nonzero channel-start corrections. The maximum absolute weight difference was below 5.0 × 10⁻¹⁶ against the study implementation and 1.38 × 10⁻¹⁴ against direct integration.

Synthetic checks covered reflection, outward flow, returning current after exit, no motion and invalid positions. The new form uses sorted spans and cumulative reciprocal sums to avoid a dense array of cells by release times.

## Physics

The support describes travel within one channel where each cell has equal volume. It does not establish the true sensor location.

## Prediction

Numerical agreement is separate from the skill of a salt correction.

## Decision

Retain the portable operator for research. Keep activation dependent on an independent model test.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the portable operator for research. Keep activation dependent on an independent model test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-parcel-kernel-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-parcel-kernel-20261228.json)
