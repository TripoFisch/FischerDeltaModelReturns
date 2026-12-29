# Can fading uncertain phases reduce bad long-range temperature forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-weak-phase-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Fading a poorly repeated wave had very little effect.

## Question

Does the oscillation in the model keep running after its phase becomes uncertain?

## Method

For 24 and 12.4206 hour components separately compare complex amplitudes fitted on the prior two 7-day periods on the same absolute clock. Estimate persistence as their positive normalized overlap bounded by one. Fade future amplitudes by it once per week with fractional powers. Try tidal only, both, or a hard cutoff for disagreement. Keep current absolute temperature fixed.

## Measured

Require exact fallback, no future temperatures or site parameters. Use delta-spring-neap-heat checks. No recalibration on the test season.

## Results

Reducing the lunar wave, reducing both or dropping a reversed phase changed whole-season daily RMSE by less than 0.02% in each group and year.

The two-component fade passed the 2024 interior check alone. None passed all seasons and locations.

## Physics

A small hourly oscillation often averages out over a full day.

## Prediction

No repeatable daily forecast gain was established.

## Decision

Keep the short-period cycle estimate.

## Limitations

Public sensor 25, 12 Delta stations. Compare all 142 starts at 08 UTC July 1 through November 19, 336 hours each. Explore only 2024 and 2026. No use of 2025. No production edits, sealed experiments stay sealed. No arrival archives or other model here. Same paired clocks, 18 of 24 hours per day. Reject any whole, second-week or last-day regression in daily RMSE, daily MAE or hourly RMSE in either group versus the guarded solar control. Check raw solar also. Require best daily RMSE in both groups, no site or month regression beyond 5%, no worse result on spaced starts and no dependence on one station for all gain. Keep temperature-only habitat flags separate. If a proposed meteorological cycle survives on both years, freeze the reference and use 2023 once after registration. No change to the 2025 result.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the short-period cycle estimate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-weak-phase-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-weak-phase-20261228.json)
