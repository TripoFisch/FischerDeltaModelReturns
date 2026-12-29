# Is any transfer caused by the openings or by the waterways behind them?

Would the same opening help the original network as much as the measured network? Does the registered transfer depend on a few exceptional days?

## Design

Take the single all-active three-inlet network using the published spans and beam widths, called braid0full_geometry. Use the originally derived approximately 1,500 m survey sections. On the same physical survey verify the exact midsection bisection at half that spacing. Both dimensions at 300 and 150 seconds. Keep the original Manning n of 0.026, the Veerse connection, the surveyed 2019 inundation data and the unchanged threshold and operator rule. The prior exploratory test failed when changing survey kernels together with grid spacing. Do not repeat that geometry change inside this numerical test.

Match three interior targets only on native ten-minute clocks where the exterior also reports. Drive all four models solely with measured Roompot Buiten from the first instant, scoring after 48 hours of spin-up. Include the last endpoint once. Withhold any window with exterior data missing in those first 48 hours, at its endpoint or with any exterior gap over 30 minutes. Require all original validation checks on site, units, fixed time offset and quality. No interpolation of target stages. Preserve both the paired readings and pairs where both report quality code 00.

Use the unchanged Eastern Scheldt native model and carrying the outside level inland as controls. Also repeat the old unchanged network with only the published opening changed. Compare all four models at each step with no time shift, site-specific correction or mean removal from the primary metric. Do not choose a new candidate after the measurements are opened.

Cross the two networks with three opening rules. The first two are current and the published span and beam geometry at the unchanged coefficient. The third uses the published 17,550 m² effective opening only once at unit coefficient. The last is a barred diagnostic because of its storm regression. Compare the error reduction for the changed network at each aperture and the aperture change at each network. Report the difference of differences, station RMS, modeled and measured principal lunar amplitudes and delays, and total volume exchanged. No linear attribution or additive gain is assumed.

Repeat the fixed candidate and two native controls with each one-day block omitted once and each contiguous three-day block omitted once. Compute changes in equal-site RMS on both quality panels without changing the simulated boundary. Compare flood and ebb evidence by the sign of the exterior stage change as a proxy, not direct velocity. Keep daily counts, differences and the full-period test. The 14 days are not statistically independent.

## Evidence and decision

Report effects at both 300 s and 150 s. Use complete native pairs on the same clocks as the transfer. For a robust advantage require the transfer to retain its ≥1 percent mean gain and no station more than 5 percent worse under every blocked omission against both native controls, or flag the dependence. Support lapses, numerical defects and evidence against the mechanism remain visible. No replacement candidate. These checks cannot overrule the primary acceptance rule.

## Calendar and protection

Reserve 1 April 00 UTC through 17 April 00 UTC 2021 and 1 October 00 UTC through 17 October 00 UTC 2022 at Roompot Buiten, Roompot Binnen, Stavenisse and Marollegat. Restrict exterior and target use to these windows. Store the authorized public responses outside Git. Do not open the time series before the full model, validation source, development evidence, request receipts and scoring protocol are frozen. Only request metadata, byte counts and digests may be inspected in advance. No 2025 measurements, C97, other protected data, package changes, previous studies’ reserved series, changes to the operator or website. Keep heavy work solely on the user’s research guest.

## Limits

These measurements can challenge a transfer of tidal hydraulics. Forecast skill needs the exterior level that was actually known at issue time. Reconstructing an observed boundary and holding every other parameter fixed does not establish that skill.

The survey stores many secondary branches in active sections rather than separate hydraulic paths. A single exterior head and a fixed opening law can be wrong. No closed-barrier or discharge validation is implied by an ordinary tidal replay.
