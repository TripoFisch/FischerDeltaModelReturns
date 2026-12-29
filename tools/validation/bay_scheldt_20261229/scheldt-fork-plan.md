# Does one fixed three-inlet estuary transfer across two new spring and autumn tides?

The first numerical refinement also altered the survey. Does a single unchanged estuary, with only the distance and time steps halved, still improve three gauges against both original controls?

## Design

Take the single all-active three-inlet network using the published spans and beam widths, called braid0full_geometry. Use the originally derived approximately 1,500 m survey sections. On the same physical survey verify the exact midsection bisection at half that spacing. Both dimensions at 300 and 150 seconds. Keep the original Manning n of 0.026, the Veerse connection, the surveyed 2019 inundation data and the unchanged threshold and operator rule. The prior exploratory test failed when changing survey kernels together with grid spacing. Do not repeat that geometry change inside this numerical test.

Match three interior targets only on native ten-minute clocks where the exterior also reports. Drive all four models solely with measured Roompot Buiten from the first instant, scoring after 48 hours of spin-up. Include the last endpoint once. Withhold any window with exterior data missing in those first 48 hours, at its endpoint or with any exterior gap over 30 minutes. Require all original validation checks on site, units, fixed time offset and quality. No interpolation of target stages. Preserve both the paired readings and pairs where both report quality code 00.

Use the unchanged Eastern Scheldt native model and carrying the outside level inland as controls. Also repeat the old unchanged network with only the published opening changed. Compare all four models at each step with no time shift, site-specific correction or mean removal from the primary metric. Do not choose a new candidate after the measurements are opened.

## Evidence and decision

Require both windows, both time steps, both hydraulic grids and both quality panels to give at least one percent lower three-site mean RMS than the current component and at least one percent lower than the old graph with the same opening. Beat carrying the exterior inland at each mean. Require no station more than five percent worse than either native control and at least 90 percent support at each station and mask. Treat any violation as a failed transfer regardless of a large headline advantage.

Require identical closure starts and first closed instant to the current component, less than 0.01 m³/s leakage when shut, no negative power worse than −1 W, integrated volume error below 0.1 percent of a half-cycle prism and positive wetted channel area. Require less than 2 cm change in the three-site mean RMS and less than 5 cm in each station RMS for each step and spacing refinement. Preserve every failure. Do not substitute dates, targets or grid choices.

## Calendar and protection

Reserve 1 April 00 UTC through 17 April 00 UTC 2021 and 1 October 00 UTC through 17 October 00 UTC 2022 at Roompot Buiten, Roompot Binnen, Stavenisse and Marollegat. Restrict exterior and target use to these windows. Store the authorized public responses outside Git. Do not open the time series before the full model, validation source, development evidence, request receipts and scoring protocol are frozen. Only request metadata, byte counts and digests may be inspected in advance. No 2025 measurements, C97, other protected data, package changes, previous studies’ reserved series, changes to the operator or website. Keep heavy work solely on the user’s research guest.

## Limits

These measurements can challenge a transfer of tidal hydraulics. Forecast skill needs the exterior level that was actually known at issue time. Reconstructing an observed boundary and holding every other parameter fixed does not establish that skill.

The survey stores many secondary branches in active sections rather than separate hydraulic paths. A single exterior head and a fixed opening law can be wrong. No closed-barrier or discharge validation is implied by an ordinary tidal replay.
