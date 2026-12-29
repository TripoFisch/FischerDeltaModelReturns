# Can a tidal flat fill slowly enough to alter the wave reaching a gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intertidal-delay-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Most of the new storage had a short calculated filling time. Adding the resulting lag gave little extra accuracy.

## Question

Does a finite filling time improve the immediate-storage response without fitting any travel times or roughness to the stations?

## Method

On each grid use the existing compound-drag solution and its earlier eight-constituent calibration-year tide at every pressure cell. Estimate the incremental wet surface as covariance of tide with the cell's changing water volume divided by tide variance, using alternating hours and the skipped hours independently. For the known wet cells take local depth plus tide clipped at zero. For newly accessible parcels take the excess over their highest sill clipped at zero. Each parcel appears once. Preserve initial pressure paths, baseline depths, section areas, resistance coefficients, rotation and horizontal discharge support exactly. This isolates storage from transport.

For the additional reachable storage derive a filling time by dividing effective flat area by the summed long-wave access of all directly incident wet-to-flat openings. Use a 60 m width per contact and the training tide average of √(g h) using the shallower adjacent depth, including zero when dry. The core pressure and flat level exchange equal and opposite water. At frequency ω the passive surface contributes its effective capacity divided by (1 + iωτ). This term delays the surface and removes energy. Distinguish active, passive and inaccessible storage. If newly reactive storage lacks a viable connection, reject that geometry rather than forcing an exchange time.

Check a forced one-pool response against the analytical storage, delayed exchange and mean work. Check a symmetric pair of equal stages, opposite levels, a closed path, a permanently dry saddle and a coupled small basin separately. Require zero net shallow crossing discharge, nonnegative mean dissipation and direct calculation of active plus delayed volume changes. Verify that setting new paths and delayed storage to zero recovers the original rotating balance on the same grid.

Reuse Sturgeon’s earlier 14-day historical tide and current replays, with the 2022 San Francisco tide coefficients driving 2023 and 2024 and the earlier 2020 coefficients driving 2021. Use the identical 56 frequencies, 336 target hours, eligibility rules, 1 h and 5 h gaps, and the same prior-only measured corrections. No observed future tide, velocity, river flow or pressure is a driver. Compare all fixed alternatives without selecting again between years. These are familiar calendar years, with archives compiled after the fact. A separate year tests transfer within this study. It cannot certify unseen or operational performance.

Check separately each grid and period. Use the archived compound-drag method without stage-dependent area as the primary physical benchmark. Compare against the original fixed-drag survey solver, separate local tide or current estimates, NOAA harmonic predictions where supported and holding the last reading. Preserving a tidal feature in a physical method is useful for further testing only. Forecast use requires independent improvement over the available local and published controls. Retain the existing rule that each pressure solution has normalized budget residuals below 10⁻⁷ and nonnegative dissipation.

## Measured

For the five interior water levels require the prior paired gain tests across 2023, 2024 and 2021. Equal-station whole and second-week RMS errors must fall by at least 1%, short and day-14 errors cannot grow, no site and lead band can worsen by over 5%, and the whole-period gain must persist when each launch is left out. Require no overall regression on finite readings with flags relaxed, five-hour input gaps, disjoint repeats and strict common placements. Keep stage results separate from current measurements.

For each supported meter and year require at least 1% lower vector RMS error in both whole-period and second-week tests, no additional wrong flood directions above 0.1 m/s absolute measured along-channel speed, no short or final-day regression and lower error on each supported earlier-input and spaced check. Keep all unsupported records visible. A better point prediction cannot authorize a change to the volume transport.

## Results

Median times ranged from 24 to 26 s. The longest was about 108 minutes. Each positive patch had an available feeding contact on both phase samples.

The 600 m 2024 error declined from 14.304 cm with immediate filling to 14.298 cm with delay. The control was 14.154 cm. No grid and year passed against the earlier water levels.

## Physics

The forced single pool reproduced the analytical storage and energy loss. Coarse contacts cannot identify the delay at actual narrow gates.

## Prediction

The small change against flooding alone failed the gain criterion. Current gains remained location and grid specific.

## Decision

Reject the filling-time change as a standalone forecast method. Keep the independent tank tests.

## Limitations

The representative access section omits channel convergence, barriers within a 60 m pixel and the spatial variation in tidal phase within each footprint.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the filling-time change as a standalone forecast method. Keep the independent tank tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intertidal-delay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intertidal-delay-20261229.json)
