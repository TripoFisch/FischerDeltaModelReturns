# Can two successive forecasts reveal a moving front before a gauge reports?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/successive-issue-drift-20261231.html) · Forecast verification · 2026-12-31 · running

The December 31 run was published at 06:37:35 UTC, but the nominal forecast clock was 04:45 UTC. The separate outage trial sealed 4,278 forecast pairs across 46 points at 06:45:33 UTC. These include 1,953 flow, 2,139 conductivity and 186 salinity targets. All start at or after 07:45 UTC. No observations were loaded.

## Question

Can changes between consecutive model runs improve the newer forecast during a station archive outage?

## Method

At the first completed Bay publication after 06:20 UTC on December 31 a clock mismatch suppressed archival station baselines. The original public trajectories were preserved. For this separate forward test, freeze the 01:15 and 04:45 UTC issue pair from that recovered ledger. Never inspect verification observations before sealing the new forecasts. Stop at 07:30 UTC if the freeze has failed. Predictions must lie strictly after the actual seal and before the earlier forecast ends. No later replacement. Count the shorter common coverage and report the missing tail.

Use the same point id, region, source, measurement, variable and station in both issues. Compare river discharge and Delta flow, specific conductance and salinity separately. At every common target, interpolate the earlier forecast onto the newer clock only between two real values up to six hours apart. For each point take the typical absolute difference between old and new forecasts on the first 25 hours after publication as a cap. Test an equal blend, and an extrapolation of half the revision decaying with a 25-hour time constant. Cap the extrapolation by the typical change at that point. Keep reversible flow signed. Keep salinity and specific conductance nonnegative. These are point estimates and never drive the conservation solver.

The primary hypothesis is that the damped extrapolation reduces error compared with the newer run over the first 24 hours. Test the equal blend as a second, competing explanation for noisy revisions. Report raw errors by site and variable, point wins, losses and ties, and matched DSM2 errors in the Delta only. Use a single nearest actual reading per lead within 30 minutes on exactly matching support. Keep original gauge values, require at least 12 distinct shared hours in the first day, and report support through the earlier run's last common target as a secondary outcome. Do not mix physical units. Do not promote on one event. Do not use these results to score the missed salt, Cache, Feather or Vernalis registrations.

## Measured

Number of future paired predictions by quantity and station.

Same-target root mean squared error by method, in each original unit.

## Results

The December 31 run was published at 06:37:35 UTC, but the nominal forecast clock was 04:45 UTC. The separate outage trial sealed 4,278 forecast pairs across 46 points at 06:45:33 UTC. These include 1,953 flow, 2,139 conductivity and 186 salinity targets. All start at or after 07:45 UTC. No observations were loaded.

The original files were indexed after publication. No later sensor data were inserted into the issue. The archive digest is 5a36526407536c442e55704966b0ece95996a92e7e19717fa0341c1d6f0dc2be.

Forty-six points. The 07:15 UTC snapshot precedes the first target at 07:45 UTC. No measured comparison is due yet. Keep this study open.

At 12:15 UTC the two forecasts could be paired with one reading each at 29 of 46 locations. No location had a complete window.

## Physics

Diagnosis pending.

## Prediction

Pending independent measurements. Counts describe support only.

## Decision

Leave all operating forecasts and scores unchanged.

## Limitations

No fresh station information enters the forecast. Correlated errors can persist across both issues.

These are successive model runs with uneven nominal origin spacing. Results cannot establish a general effect.

## Reproduction

Use the registered cutoffs and the retained, timestamped inputs.

Run sealed_forecast_pairs_20261231/sealed_pairs.py PRIVATE_STUDY_ROOT OBSERVATION_FOLDER NEW_REPORT with the original locked predictions and a separately timestamped monitor export. Verify the stored seal against lock-receipt.json. Retain unmatched and provisional counts. The files under the private root never change.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · The December 31 run was published at 06:37:35 UTC, but the nominal forecast clock was 04:45 UTC. The separate outage trial sealed 4,278 forecast pairs across 46 points at 06:45:33 UTC. These include 1,953 flow, 2,139 conductivity and 186 salinity targets. All start at or after 07:45 UTC. No observations were loaded.
- 2026-12-31 · The evaluator reread the original receipt and predictions, rejected unconfirmed observations, and returned identical results twice. Four constructed tests passed. Forty-six points. The 07:15 UTC snapshot precedes the first target at 07:45 UTC. No measured comparison is due yet.
- 2026-12-31 · Recorded early observation coverage only. Retain all forecasts as originally sealed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/successive-issue-drift-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/successive-issue-drift-20261231.json)
