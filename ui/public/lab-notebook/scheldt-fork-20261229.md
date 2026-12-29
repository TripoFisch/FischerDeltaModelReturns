# Does one fixed three-inlet estuary transfer across two new spring and autumn tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/scheldt-fork-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

October 2022 improved at every gauge. The second test could not be completed because the entire spring Marollegat record was missing.

## Question

The first numerical refinement also altered the survey. Does a single unchanged estuary, with only the distance and time steps halved, still improve three gauges against both original controls?

## Method

Take the single all-active three-inlet network using the published spans and beam widths, called braid0full_geometry. Use the originally derived approximately 1,500 m survey sections. On the same physical survey verify the exact midsection bisection at half that spacing. Both dimensions at 300 and 150 seconds. Keep the original Manning n of 0.026, the Veerse connection, the surveyed 2019 inundation data and the unchanged threshold and operator rule. The prior exploratory test failed when changing survey kernels together with grid spacing. Do not repeat that geometry change inside this numerical test.

Match three interior targets only on native ten-minute clocks where the exterior also reports. Drive all four models solely with measured Roompot Buiten from the first instant, scoring after 48 hours of spin-up. Include the last endpoint once. Withhold any window with exterior data missing in those first 48 hours, at its endpoint or with any exterior gap over 30 minutes. Require all original validation checks on site, units, fixed time offset and quality. No interpolation of target stages. Preserve both the paired readings and pairs where both report quality code 00.

Use the unchanged Eastern Scheldt native model and carrying the outside level inland as controls. Also repeat the old unchanged network with only the published opening changed. Compare all four models at each step with no time shift, site-specific correction or mean removal from the primary metric. Do not choose a new candidate after the measurements are opened.

## Measured

Require both windows, both time steps, both hydraulic grids and both quality panels to give at least one percent lower three-site mean RMS than the current component and at least one percent lower than the old graph with the same opening. Beat carrying the exterior inland at each mean. Require no station more than five percent worse than either native control and at least 90 percent support at each station and mask. Treat any violation as a failed transfer regardless of a large headline advantage.

Require identical closure starts and first closed instant to the current component, less than 0.01 m³/s leakage when shut, no negative power worse than −1 W, integrated volume error below 0.1 percent of a half-cycle prism and positive wetted channel area. Require less than 2 cm change in the three-site mean RMS and less than 5 cm in each station RMS for each step and spacing refinement. Preserve every failure. Do not substitute dates, targets or grid choices.

## Results

The registered surveyed network and physical spans averaged 15.250 cm RMS at 300 s, compared with 54.683 cm on the original network, 51.772 cm with the same new opening on the old network and 54.889 cm for copying the exterior level.

Refining the hydraulic intervals on the same survey gave 15.254 cm. Halving the time step gave 15.253 cm before refinement and 15.257 cm after it. Both quality panels passed for October.

All 2,305 Marollegat timestamps in April 2021 held code 99. The original series was empty after the agency gaps were removed. The prescribed two-period transfer therefore failed its support requirement.

## Physics

The fixed survey retained volume under refinement. No closure occurred in the supported period, so this test cannot validate barrier motion.

## Prediction

One independent measured-exterior case agreed better. Actual forecast skill and a second season remain unresolved.

## Decision

Keep the surveyed branches as a research candidate. Withhold a two-season conclusion and preserve the original missing period.

## Limitations

These measurements can challenge a transfer of tidal hydraulics. Forecast skill needs the exterior level that was actually known at issue time. Reconstructing an observed boundary and holding every other parameter fixed does not establish that skill.

The survey stores many secondary branches in active sections rather than separate hydraulic paths. A single exterior head and a fixed opening law can be wrong. No closed-barrier or discharge validation is implied by an ordinary tidal replay.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the surveyed branches as a research candidate. Withhold a two-season conclusion and preserve the original missing period.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/scheldt-fork-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/scheldt-fork-20261229.json)
