# Repairing channel-to-land transfers without claiming a forecast gain

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-exact-land-exchange.html) · Delta salinity · 2026-12-04 · completed

The old soil law and channel solver could each close their own ledger while exchanging different amounts. Exact signed transfers fix that defect. In four historical cases the observed EC change was negligible and slightly adverse in daily MAE, so this was an accounting improvement rather than a skill breakthrough.

## Question

Can land and channel use exactly the same constituent transfers at their actual connecting ports, including reversals, simultaneous directions and restart?

## Method

Integrate each withdrawal using the actual node mixture at each transport substep. Handle every drain/diversion/seepage port separately by sign and attached node; share the available soil inventory limit among all positive returns.

Keep the prescribed default unchanged; retain an explicit research legacy comparator and versioned restart compatibility. Keep soil water fixed and record exterior transfers, own sources and analysis additions separately.

Freeze four serial August-to-December replays: archived baseline, current legacy, corrected soil exchange and prescribed drainage, all on the same archived HYDRO and initial conditions.

Score all eight fixed stations in four previously examined 14-day windows. This is a retrospective notebook entry about a plan that was actually frozen before this comparison, not a newly invented preregistration.

## Measured

Exact baseline parity in 13 saved fields, independent channel/soil/combined ledgers, all station/day harms and shared support masks.

An adversarial synthetic case covering different attached nodes, simultaneous opposing flows, reversals, oversized returns and unrelated exterior ports.

## Results

Largest weekly channel/land transfer mismatch fell from 19,581,780.50 to 0.001354 EC-times-m3 proxy units. Relative to gross land transfer it fell from 3.495e-4 to 1.172e-14.

Largest normalized combined residual fell from 2.079e-7 to 2.652e-9; the remaining channel numerical residual is retained, not called zero.

Legacy versus corrected daily MAE changed by +0.000066, +0.000109, +0.000167 and +0.000291 uS/cm for October 3, October 18, November 2 and the November 17 storm. All are negligible harms; small RMSE improvements are equally negligible.

Of 446 accepted station-days, 195 improved and 251 worsened. The largest individual daily increase was 0.001571 uS/cm. The complete receipt retains every station and day.

Baseline parity was exact. An independent audit verified all 128 station-by-branch score rows, daily masks/aggregates and 140 runtime-package file hashes. The integrated compute tests passed 1,444 tests, with nine optional-reader skips and one deselection.

## Physics

The fix makes the represented channel/soil exchange internally consistent to floating-point precision. EC-volume is still a proxy; this does not close dynamic soil water or establish actual dissolved-salt mass accuracy.

## Prediction

No material observed salinity improvement. Errors of hundreds to thousands of uS/cm remain and dominate this tiny correction. Four model variants on one water archive are not four independent forecasting systems.

## Decision

Retain the sound accounting and restart fix. Continue larger source, initialization and spatial/tidal transport attribution; do not promote stateful soil chemistry solely from this result.

## Limitations

All four windows were reused, with known archived forcing and latest-revised observations. Bacon Island storm days 3 and 4 failed the fixed coverage threshold for every candidate.

Fixed soil water and prescribed initial soil EC, old depth-averaged geometry and uncertain chemistry remain. No rain/ET, flooded geometry, offshore re-entry or as-issued forecast validation.

A channel-only EC-to-kappa conversion now rejects stateful land rather than silently leaving its inventory and sources in different units.

## Reproduction

Run salinity_exchange/run.py against the immutable frozen closure, the ad62864 baseline and separately hashed land-region inputs; then run score.py.

Run signature: 04543e15b8bc758df062e42153aa50d36c5f8ee66a6de655304bcaa05468e847. The four integrations used 534.8 CPU seconds in the one-CPU, 8 GiB research slot; hashing/scoring overhead is additional.

## Record history

- 2026-12-04 · Retrospective entry from the completed, frozen and independently audited comparison. Physical and predictive verdicts deliberately separated.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-exact-land-exchange.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-exact-land-exchange.json)
