# Does eliminating redundant unknowns cure spurious flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-numerical-control-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Eliminating redundant openings restored the original assembled pool.

## Question

Can equivalent ungated apertures be represented without a numerical disturbance?

## Method

In an isolated preprocessor eliminate only zero-start, permanently closed, ungated orifices. Merge only proportional coincident orifices with the same invert and direction, after confirming balance of both coefficients and starting flow. Restore logical output columns by direct scatter. Check each input before and after preparation on six historic starts and exercise sign changes. Do not merge active ports at different nodes.

## Measured

Require exact recovery of assembled original inputs and conservation in logical columns to machine precision. This allows restoring numerical equivalence only. It cannot validate a new route or a causal interpretation of differences on other layouts.

## Results

The free, coincident and permanently shut cases were checked on all six starts. Merging and scattering retained the original column order and starting flow.

Distinct active nodes were rejected by the reduction. Reconstituted flow sums matched to rounding error.

## Physics

The reduction is valid only for the narrowly tested ungated and proportional or inactive openings.

## Prediction

This check removes duplicate equations. It cannot predict behavior across distinct routes.

## Decision

Keep the exact reduction as a control. Do not coalesce real flow paths.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the exact reduction as a control. Do not coalesce real flow paths.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-numerical-control-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-numerical-control-20261228.json)
