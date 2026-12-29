# Are the Alviso comparisons independent of later water readings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-audit-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Hiding every future water reading left 285 stored prediction traces exactly unchanged. The late warm-period ranking differs from the full-period ranking.

## Question

Do the same forecast values reappear if we hide all future water readings, and do the reported late-lead scores agree with private point traces?

## Method

The archive, field results and all primary selections are now known. This is a reproducibility audit. Fix the 2016 choices and both 2017 tests unchanged. In each supported primary issue replace the target and all later instrument values with a sentinel before slicing its inputs. Repeat the corresponding local, conductance and alternative weather forecast without using the target support gate. Compare with the previously written prediction traces. Never alter the original data.

Recompute common-mask temperature error, upper observed decile, daily coverage, days 1–3, 4–7, 8–14, pre- and post-grid switch, absolute exposure errors and separately the effect of removing each of the two 2017 launches. Compare the week-two and hottest-period ordering with the original complete-issue ordering. Test separate station and six-hour weather views. Report paired counts. Count flagged jumps and unsupported bins in conductance.

## Measured

Require matching launch-only predictions to within 10⁻⁹ in the variable’s native units, preservation of observed masks, and agreement of the original pooled results to 0.000002°C. Report where the sign changes even if the error accounting passes. Keep the original decisions unchanged.

## Results

The audit covered 45 distinct temperature forecasts at six station launches and 15 conductance forecasts at one. All prelaunch water inputs and all resulting predictions matched the stored traces. Common-mask recomputation reproduced the reported RMSE totals.

The weather-assisted response improved complete-period hottest-decile error from 1.276 to 1.190°C but worsened its week-two value from 0.660 to 0.787°C. It also lost during the first three days overall.

The initial development run stopped before prediction on a tuple versus JSON array comparison. The replay converted coordinates to lists and verified identical full metadata. Forecast code and choices were unchanged.

## Physics

The audit isolates arithmetic and use of later readings. It cannot establish a physical exchange mechanism or rule out historical revisions.

## Prediction

Earlier publication times are unknown and the meteorological forecast was recreated. No new forecast qualification follows from this check.

## Decision

Retain the original decisions and preserve the issue, clock and exposure breakdowns alongside the reproducible traces.

## Limitations

This can detect water-reading leakage in the scoring script. It cannot recover publication times, field sensor accuracy, an archived operational weather cycle or additional independent storms.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the original decisions and preserve the issue, clock and exposure breakdowns alongside the reproducible traces.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-audit-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-audit-20261229.json)
