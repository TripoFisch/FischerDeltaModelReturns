# Was the finer network changing the channel as well as the solver?

The fine grid destabilized a promising western branch. Does that result reflect actual hydraulic instability, or do the section footprints change when the computational spacing changes?

## Design

Keep every earlier ranking and failed refinement. Their kernel uses two computational spacings, so refining the hydraulic mesh also narrows the bed footprint. Compare minimum section area, neighboring area ratio and effective depth at both spacings on the same assigned pixels. Identify the channel and station number reported by the failure logs and distinguish zero and one-based indexing. Do not move or remove a problem channel.

First, preserve the exact original piecewise linear cross sections along distance. Place one hydraulic section halfway between each pair, with widths and wetted perimeter the average of the original curves on the union of both level tables. Verify interpolation conserves the original reference volume, area and the ±1.5 m checks for every reach. This is a pure numerical convergence test.

Second, recalculate the original survey with a fixed 3,000 m triangular support radius. Weight by the actual trapezoidal support including half cells at the endpoints before normalizing each source pixel. This keeps the spatial footprint fixed at about the original two nominal spacings and treats the endpoint width consistently. Use 1,500 m and 750 m computational spacing with this same spatial kernel. Report volume and roughness checks at both resolutions.

Run the braid under all three apertures with fully active water and with −4 m and −6 m finite storage openings. Preserve the prior 300 s and 150 s steps, quality and clock screens, exterior source and numerical health criteria. Use selected original ledger entries to verify the unmodified coarse graph. Keep all failures.

Use only the authorized development records. The primary comparisons are the fully forced 10 days 17 hours and 60 hours of Storm Pia, each using exact common ten-minute observations at Roompot Binnen, Stavenisse and Marollegat. The exterior Roompot level is the only measured input. Compare against the same component, the previous physical aperture at unchanged coefficient and copying the exterior to all sites. Repeat the original common-clock calendar as an initialization warning. Propagate unsupported coverage, raw and exact code 00 paired screens and any failures. No measurement-based adjustment of phase, level or magnitudes. Keep the external time series unmodified on the quality subset.

Compare station RMS error, signed and centered error, largest stage and its timing, M2 gain and phase, separate signs of exterior stage change, closure, and integrated volume checks. Require zero operational gate changes except the named tests. Compare at five minutes and halve the step for serious candidates. Use the same three stations throughout, no spin-up relief for storm, and score fixed closure intervals separately.

## Evidence and decision

Withhold any new operational selection. To consider one candidate on the fresh dates, require at least 90 percent paired data, at least 1 percent lower mean RMS on each fully supported development period, no more than 5 percent station regression and no mean loss to carrying the exterior. Retain those safeguards at half step and on the 00 panel. Keep the incomplete period visible. Require one closure during Pia, none during ordinary tides, less than 0.01 m³/s leakage when fully sealed, no adverse pressure work worse than 1 W and net storage drift below 0.1 percent of a representative tidal prism. Explain conflicts with the older incomplete comparison if present. Retain all weaknesses, and do not promote any correction on these cases alone.

These are new research alternatives after inspecting development failures. They do not overwrite original model scores or convert a failed earlier refinement into a pass. Keep the original reserved decision independent. Demand both numerical and original station criteria before reporting a transferable method. Require less than 2 cm change at the three-site average, 5 cm at every station and no new solver failure. Do not adjust roughness, phase, water level or channel anchors.

## Calendar and protection

Use the same four Rijkswaterstaat stations and no other observed waterways. Preserve the continuous ordinary, original and Pia calendars from the prior study as known development cases. For a single fresh test reserve the externally queried 1–17 February 2022 UTC and 1–17 September 2021 UTC selected in advance. Until all calibration decisions and validation scripts have been fixed, inspect authorization, byte sizes, HTTP status, hashes and general source format only. No time-series or score access to those two tests. If access fails the pre-registered validation decision remains pending. Exclude 2025, C97 and all other protected windows. Geometry from other dates cannot stand in for issued forecast knowledge. Preserve production, previous studies and raw archives. Run numerical jobs only on the designated research guest.

## Limits

An intentional change in cross-section support changes conveyance. Numerical stability on a fixed survey is distinct from geometric accuracy. The inlet operation is a known source of error.

These are measured-boundary hydrodynamic replays. Full real-time issue support and operational validation are separate questions. A 2019 survey and point gauges can differ in geometry, spatial support and surveyed period.
