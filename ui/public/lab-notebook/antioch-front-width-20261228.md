# Where does ordered transport help at Antioch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/antioch-front-width-20261228.html) · Delta salinity · 2026-12-28 · completed

Changing the width of the salt front did not fix the loss farther inland.

## Question

Is the six-start local gain a result of donor flattening, subcell memory or mixing at the wrong scale?

## Method

Repeat only in reach 51. Compare the same single donor and ordered controls with two different ways of treating spreading. First use one diffusive interface across equal wet halves at half-cell spacing, with exact exponential decay of the residual difference. Second keep a persistent front only within monotonic water. Reset its contrast at local extrema and bound both half concentrations by the nearest cell means. At boundary cells include the contemporaneous mixed node. Apply each constraint after every remap, conservatively. Compare with the identical reach single donor and a zero-edit policy.

## Measured

Require a reduction of median RMSE and MAE and wins on most dates at Antioch, lower median RMSE than the same-reach flat control, no loss of matched QUAL wins for full period or first five days and smaller mean full-period matched error. Check half and whole tracer closure under 1e-8 on the marked reach.

## Results

With only Antioch edited, a single mixed cell improved the local median RMSE by 1.37%. Half-cell diffusion improved it by 1.05% and monotone bounds by 0.80%.

The two ordered options won 17 of 21 against QUAL, but their largest full-window site losses were 11.06% and 8.22%. The single donor lost 15.26% at its worst site.

## Physics

A local gain can come from the amount of mixing as well as from keeping parcels in order.

## Prediction

Neither ordered option beat its local single-donor control or protected the wider Delta. The frontspread series was rerun under a distinct name after an output collision. It reproduced all earlier station and competitor scores.

## Decision

Retain the original solver. Do not infer a benefit from ordering alone.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the original solver. Do not infer a benefit from ordering alone.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/antioch-front-width-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/antioch-front-width-20261228.json)
