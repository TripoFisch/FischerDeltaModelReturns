# Does drainage at low tide matter more than inundation at high tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intertidal-empty-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Letting the original surface drain without adding high-water storage worsened average water-level errors in every replay.

## Question

What happens to historic 14-day Bay levels and local currents if only the lower part of the intertidal storage is allowed to empty?

## Method

On each grid use the existing compound-drag solution and its earlier eight-constituent calibration-year tide at every pressure cell. Estimate the incremental wet surface as covariance of tide with the cell's changing water volume divided by tide variance, using alternating hours and the skipped hours independently. For the known wet cells take local depth plus tide clipped at zero. For newly accessible parcels take the excess over their highest sill clipped at zero. Each parcel appears once. Preserve initial pressure paths, baseline depths, section areas, resistance coefficients, rotation and horizontal discharge support exactly. This isolates storage from transport.

First use only already-mobile storage, debited for the part of the earlier tide that left a pixel dry. Freeze one positive area per patch. Verify exact agreement with the archived fixed-area method when the area correction is set to zero.

Reuse Sturgeon’s earlier 14-day historical tide and current replays, with the 2022 San Francisco tide coefficients driving 2023 and 2024 and the earlier 2020 coefficients driving 2021. Use the identical 56 frequencies, 336 target hours, eligibility rules, 1 h and 5 h gaps, and the same prior-only measured corrections. No observed future tide, velocity, river flow or pressure is a driver. Compare all fixed alternatives without selecting again between years. These are familiar calendar years, with archives compiled after the fact. A separate year tests transfer within this study. It cannot certify unseen or operational performance.

Check separately each grid and period. Use the archived compound-drag method without stage-dependent area as the primary physical benchmark. Compare against the original fixed-drag survey solver, separate local tide or current estimates, NOAA harmonic predictions where supported and holding the last reading. Preserving a tidal feature in a physical method is useful for further testing only. Forecast use requires independent improvement over the available local and published controls. Retain the existing rule that each pressure solution has normalized budget residuals below 10⁻⁷ and nonnegative dissipation.

## Measured

For the five interior water levels require the prior paired gain tests across 2023, 2024 and 2021. Equal-station whole and second-week RMS errors must fall by at least 1%, short and day-14 errors cannot grow, no site and lead band can worsen by over 5%, and the whole-period gain must persist when each launch is left out. Require no overall regression on finite readings with flags relaxed, five-hour input gaps, disjoint repeats and strict common placements. Keep stage results separate from current measurements.

For each supported meter and year require at least 1% lower vector RMS error in both whole-period and second-week tests, no additional wrong flood directions above 0.1 m/s absolute measured along-channel speed, no short or final-day regression and lower error on each supported earlier-input and spaced check. Keep all unsupported records visible. A better point prediction cannot authorize a change to the volume transport.

## Results

The 2024 14-day mean gauge error increased from 14.15 to 14.49 cm at 600 m and from 14.31 to 14.64 cm at 300 m. The same direction held in 2021 and 2023.

Two of ten current records passed at 600 m and none passed on the 300 m grid. Four other meter records lacked sufficient support.

## Physics

Removing tidal storage while retaining the original pressure connections changes the tidal prism and local current. This isolates one mechanism.

## Prediction

No grid and year passed the level rules against the original surface. The Oakland current improvement did not transfer to the finer grid.

## Decision

Reject drainage alone. Compare with flooding and delayed exchanges.

## Limitations

A fixed transport geometry can move water across a section even when some storage pixels dry. The experiment tests a cycle-averaged storage effect only.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject drainage alone. Compare with flooding and delayed exchanges.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intertidal-empty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intertidal-empty-20261229.json)
