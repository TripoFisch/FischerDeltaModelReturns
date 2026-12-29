# Does a shared sensor error undo the gain from both changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-renewal-joint-20261228.html) · Delta salinity · 2026-12-28 · completed

The proposed joint sensitivity test did not qualify for a run.

## Question

An input affects both initial salt and a local estimate. Errors that pass separately may accumulate when they coincide.

## Method

Only for a restart that passes all delta-ec-reliability tests. For each passing combined method, take those same 170 archived cases and replay the matching point correction. Remove the point increment on omissions and change both level and spread on the matched calibration shifts. Position changes affect only the physical restart. Recheck the nominal predictions, single-channel results and all protected gauge estimates. Prior analysis plus its own propagated calibration error remains the control. Stop on a failed family if necessary.

## Measured

Require every perturbation to pass the seven windows and both regional and matched criteria from delta-ec-reliability. Any combined failure disqualifies that pair. If multiple pass choose the one with the lowest average full-window paired percentage change. Keep each component's separate status. No field or forecast deployment.

## Results

The precondition required a fully supported quietmean physical analysis. Omitting channel 434 failed the week-two and matched checks.

The point estimate with surviving water passed its separate tests. It cannot supply the missing physical qualification. No joint perturbation was scored here.

## Physics

A reading affects the two calculations through different routes.

## Prediction

No joint evidence is inferred from component checks.

## Decision

Stop this branch. Keep only the separately qualified point estimates.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Stop this branch. Keep only the separately qualified point estimates.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-renewal-joint-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-renewal-joint-20261228.json)
