# Can the tide itself set the right drag in the Bay channels?

Can the unstructured water model estimate local drag from its own two-component currents and improve both tide height and current direction?

## Design

Use every conservative simplified grid that passes the earlier audit. Keep 0.020 Manning roughness. Replace the reference 0.5 m/s drag speed with mean speed cubed divided by mean squared speed in each triangle. Evaluate a single elliptical lunar tide and an independent eight-constituent compound tide. Iterate from the unchanged reference, taking half the update on each pass and no more than 30 passes. Include Earth rotation and both current directions.

Normalize each constituent by the San Francisco transfer and the earlier astronomical fit only. Use the existing hourly training design on alternating samples, with the skipped phases as an independent quadrature check. Keep the same 56-term final tide transfer in every case. Test uniform, rectilinear, circular, still, rotated and crossed two-frequency signals against analytic or directly summed energy and power. Retain all failed closures.

Reuse Sturgeon’s earlier 14-day historical tide and current replays, with the 2022 San Francisco tide coefficients driving 2023 and 2024 and the earlier 2020 coefficients driving 2021. Use the identical 56 frequencies, 336 target hours, eligibility rules, 1 h and 5 h gaps, and the same prior-only measured corrections. No observed future tide, velocity, river flow or pressure is a driver. Compare all fixed alternatives without selecting again between years. These are familiar calendar years, with archives compiled after the fact. A separate year tests transfer within this study. It cannot certify unseen or operational performance.

## Evidence and decision

Require the volume and Manning weighted rate mismatch below 0.1% and the energy mismatch below 0.5%, with energy mismatch also below 0.5% on shifted samples. Require the existing 10⁻⁷ linear budget limit. Compare each closure directly to its paired fixed-drag solution and the earlier native model. For prediction require independent gains against statistical and published controls.

For the five interior water levels require the prior paired gain tests across 2023, 2024 and 2021. Equal-station whole and second-week RMS errors must fall by at least 1%, short and day-14 errors cannot grow, no site and lead band can worsen by over 5%, and the whole-period gain must persist when each launch is left out. Require no overall regression on finite readings with flags relaxed, five-hour input gaps, disjoint repeats and strict common placements. Keep stage results separate from current measurements.

For each supported meter and year require at least 1% lower vector RMS error in both whole-period and second-week tests, no additional wrong flood directions above 0.1 m/s absolute measured along-channel speed, no short or final-day regression and lower error on each supported earlier-input and spaced check. Keep all unsupported records visible. A better point prediction cannot authorize a change to the volume transport.

## Calendar and protection

Local research on Sturgeon 2.1.3. Use only the previously verified static January 2021 NOAA SFBOFS geometry and the original map, pressure and gauge checks in bay_fvcom_20261229, bay_shoal_20261229 and their linked Bay studies. Original controls, raw files and scripts remain immutable. No new data requests. No 2025, C97 or other protected observations or campaign dates. Run all numerical work with one processor on the designated research guest. Keep data outside Git and retain compact reproducible scientific evidence. No public score, released code or deployment change.

## Limits

The implied drag preserves total dissipation over a phase window. It can miss transient overtides, wind-driven local water motion, shear through the vertical and drying banks.
