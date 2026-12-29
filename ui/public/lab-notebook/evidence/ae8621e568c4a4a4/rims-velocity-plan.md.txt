# Do small passages and island edges change tidal current direction?

Can resolving the true mesh edge improve currents measured at four Bay stations without using local meter coefficients?

## Design

Compare the earlier 8,429-vertex model against the connected full survey, cavity and sleeve grids with ordinary nodal depth, and both simplified grids with conservative wet-volume integration. Retain the same western ocean tide, rotation, eastward wave radiation, uniform Manning coefficient and 0.5 m/s drag speed. Require all ten placements, all normalized numerical budget residuals below 10⁻⁷ and the previously registered geometric checks. Verify the legacy pressure response against its archived complex station values before scoring any new geometry. Keep every machine result with the winning rows.

Reuse Sturgeon’s earlier 14-day historical tide and current replays, with the 2022 San Francisco tide coefficients driving 2023 and 2024 and the earlier 2020 coefficients driving 2021. Use the identical 56 frequencies, 336 target hours, eligibility rules, 1 h and 5 h gaps, and the same prior-only measured corrections. No observed future tide, velocity, river flow or pressure is a driver. Compare all fixed alternatives without selecting again between years. These are familiar calendar years, with archives compiled after the fact. A separate year tests transfer within this study. It cannot certify unseen or operational performance.

Project each physical field into east and north using the inherited true-bearing check, then use the exact archived meter timestamps and retained near-surface and lower bins. Check every eligible 2023 and 2024 period against the previous native field, both older gridded controls, local mixed predictor, held velocity and the NOAA current prediction where supported. Also report the no-history view separately.

## Evidence and decision

For each supported meter and year require at least 1% lower vector RMS error in both whole-period and second-week tests, no additional wrong flood directions above 0.1 m/s absolute measured along-channel speed, no short or final-day regression and lower error on each supported earlier-input and spaced check. Keep all unsupported records visible. A better point prediction cannot authorize a change to the volume transport.

The current comparison against the previous pressure solver and local mixed predictor is per record. A domain-wide change requires every eligible record to pass both. Drop no meter because another depth or site is more favorable.

## Calendar and protection

Local research on Sturgeon 2.1.3. Use only the previously verified static January 2021 NOAA SFBOFS geometry and the original map, pressure and gauge checks in bay_fvcom_20261229, bay_shoal_20261229 and their linked Bay studies. Original controls, raw files and scripts remain immutable. No new data requests. No 2025, C97 or other protected observations or campaign dates. Run all numerical work with one processor on the designated research guest. Keep data outside Git and retain compact reproducible scientific evidence. No public score, released code or deployment change.

## Limits

A depth-averaged velocity and a point acoustic reading can differ even with a correct section flux. Meter coverage in 2023 was partial in the prior audit.
