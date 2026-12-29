# Does separating solar and lunar semidiurnal variability help?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-resolve-heat-tides-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Resolving both semidiurnal components helped average errors but failed spaced starts.

## Question

A seven-day fit struggles to distinguish the two close frequencies. Does a longer record help?

## Method

Fit the same three hourly waves and slow term, with a quadratic background over two adjacent 30-day windows. Require 20 well observed days per window. Replace only the old semidiurnal forecast harmonic with the stable part of the separated pair. Separately replace both the slow and semidiurnal terms together. Keep the anchor and daily solar response.

## Measured

Require exact control where insufficient data, same tests as delta-spring-neap-heat and a synthetic check on the combined waves.

## Results

Against the guard the separate wave pair reduced mean daily errors 0.60% and 0.62% in 2024, and 0.15% and 0.30% in 2026.

Spaced 2024 estimates lost 0.07% and 0.06%, with a 0.20% river loss on spaced 2026 starts. Adding the slow oscillation raised 2026 errors by 2.89% and 2.12%.

## Physics

Two close frequencies can be resolved over a longer window, but their fitted phases can vary.

## Prediction

The small average gains were not consistent across disjoint starts.

## Decision

Reject both replacements.

## Limitations

Public sensor 25, 12 Delta stations. Compare all 142 starts at 08 UTC July 1 through November 19, 336 hours each. Explore only 2024 and 2026. No use of 2025. No production edits, sealed experiments stay sealed. No arrival archives or other model here. Same paired clocks, 18 of 24 hours per day. Reject any whole, second-week or last-day regression in daily RMSE, daily MAE or hourly RMSE in either group versus the guarded solar control. Check raw solar also. Require best daily RMSE in both groups, no site or month regression beyond 5%, no worse result on spaced starts and no dependence on one station for all gain. Keep temperature-only habitat flags separate. If a proposed meteorological cycle survives on both years, freeze the reference and use 2023 once after registration. No change to the 2025 result.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both replacements.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-resolve-heat-tides-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-resolve-heat-tides-20261228.json)
