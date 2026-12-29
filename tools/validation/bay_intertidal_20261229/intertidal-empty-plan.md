# Does drainage at low tide matter more than inundation at high tide?

What happens to historic 14-day Bay levels and local currents if only the lower part of the intertidal storage is allowed to empty?

## Design

On each grid use the existing compound-drag solution and its earlier eight-constituent calibration-year tide at every pressure cell. Estimate the incremental wet surface as covariance of tide with the cell's changing water volume divided by tide variance, using alternating hours and the skipped hours independently. For the known wet cells take local depth plus tide clipped at zero. For newly accessible parcels take the excess over their highest sill clipped at zero. Each parcel appears once. Preserve initial pressure paths, baseline depths, section areas, resistance coefficients, rotation and horizontal discharge support exactly. This isolates storage from transport.

First use only already-mobile storage, debited for the part of the earlier tide that left a pixel dry. Freeze one positive area per patch. Verify exact agreement with the archived fixed-area method when the area correction is set to zero.

Reuse Sturgeon’s earlier 14-day historical tide and current replays, with the 2022 San Francisco tide coefficients driving 2023 and 2024 and the earlier 2020 coefficients driving 2021. Use the identical 56 frequencies, 336 target hours, eligibility rules, 1 h and 5 h gaps, and the same prior-only measured corrections. No observed future tide, velocity, river flow or pressure is a driver. Compare all fixed alternatives without selecting again between years. These are familiar calendar years, with archives compiled after the fact. A separate year tests transfer within this study. It cannot certify unseen or operational performance.

Check separately each grid and period. Use the archived compound-drag method without stage-dependent area as the primary physical benchmark. Compare against the original fixed-drag survey solver, separate local tide or current estimates, NOAA harmonic predictions where supported and holding the last reading. Preserving a tidal feature in a physical method is useful for further testing only. Forecast use requires independent improvement over the available local and published controls. Retain the existing rule that each pressure solution has normalized budget residuals below 10⁻⁷ and nonnegative dissipation.

## Evidence and decision

For the five interior water levels require the prior paired gain tests across 2023, 2024 and 2021. Equal-station whole and second-week RMS errors must fall by at least 1%, short and day-14 errors cannot grow, no site and lead band can worsen by over 5%, and the whole-period gain must persist when each launch is left out. Require no overall regression on finite readings with flags relaxed, five-hour input gaps, disjoint repeats and strict common placements. Keep stage results separate from current measurements.

For each supported meter and year require at least 1% lower vector RMS error in both whole-period and second-week tests, no additional wrong flood directions above 0.1 m/s absolute measured along-channel speed, no short or final-day regression and lower error on each supported earlier-input and spaced check. Keep all unsupported records visible. A better point prediction cannot authorize a change to the volume transport.

## Calendar and protection

Local numerical research on Sturgeon 2.1.3. Use only the previously archived Bay terrain and 2020, 2021, 2022, 2023 and 2024 tide and velocity data from bay_prism_20261229 and bay_shoal_20261229, with their existing clocks, survey masks and unavailable records. No 2025, C97, new historical requests or other protected holdouts. One CPU and 3 GiB on the designated local research guest. Use a separate run directory, keep private inputs outside Git and preserve all earlier files.

## Limits

A fixed transport geometry can move water across a section even when some storage pixels dry. The experiment tests a cycle-averaged storage effect only.
