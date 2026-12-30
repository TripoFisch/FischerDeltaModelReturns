# Can preserving the forecast heat anomaly rescue the independent-year transfer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changenormal-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Keeping each week's mean forcing removed almost all of the 2024 penalty. The remaining error still favored direct GEFS.

## Question

Did the early-hour proxy in 2024 alter the mean temperature that the seasonal model expects?

## Method

The seasonal calculation learns its atmospheric response against a defined GEFS mean. Replacing that quantity with a proxy can change the average energy signal even if day-to-day changes are plausible. This is structurally different from replaying a heat-budget solver.

## Measured

The earlier 2024 cohort contains 142 consecutive open daily starts at 08 UTC from 1 July through 19 November. The 12 gauges in two equal groups cover 533,569 matched hours spanning 22,471 station-days. There are 248,034 exact 24-hour changes in the rivers and 238,023 in the interior.

Recheck the GEFS control cycle 20 hours before every start, with 90 weather records and source modification times no later than the launch. Previous cycles supply only the three forecast points already valid 14, eight and two hours before each launch. Keep the first six forecasts unchanged until a complete week of this proxy is available.

## Results

Registered before comparing these estimates.

The direct river and interior errors of 0.9764 and 0.9093°C became 0.9807 and 0.9138°C when the total anomaly was fixed and 0.9782 and 0.9112°C for weekly conservation. Preserving the final model state alone gave 0.9817 and 0.9153°C.

With weekly conservation the errors in matched 24-hour changes were 0.4340 and 0.3245°C versus 0.4327 and 0.3236°C from direct air. Neither group improved at more than five of fourteen launch offsets for any alternative.

Before normalization the persistent inputs had daily errors of 1.0354 and 0.9642°C. Conserving the average nearly recovered direct performance but did not improve it at any gauge.

## Physics

The simulated response is sensitive to a shift in the mean weather anomaly. Removing its time integral restricts total added forcing while allowing individual days to differ. Matching the very last hourly estimate need not match the whole final day.

## Prediction

No formulation improved the direct 2024 response in both groups for absolute temperature and daily changes.

## Decision

Reject all three substitutions. Preserve the earlier forcing in this sparse seasonal setup. The geographic solver still needs another year with genuine distributed forecasts.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The single-point control forecast has three daily phases. It supplies a proxy for recent temperature rather than the observed local weekly cycle used in 2026. The 2024 point-response model differs from the three-cell hydrodynamic test. Passing in either setup cannot verify the other.

The overlapping two-week runs share many verification readings. The 14 offsets select different sets of spaced launches, and these sets are dependent. Public source modification dates alone do not show when values arrived at a forecast system.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changenormal.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T19:03:19.402364+00:00.
- 2026-12-30 · Reject all three substitutions. Preserve the earlier forcing in this sparse seasonal setup. The geographic solver still needs another year with genuine distributed forecasts. Recorded at 2026-12-30T19:10:16.853790+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changenormal-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changenormal-20261230.json)
