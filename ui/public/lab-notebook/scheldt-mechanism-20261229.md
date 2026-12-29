# Is any transfer caused by the openings or by the waterways behind them?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/scheldt-mechanism-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Replacing the water paths helped much more than changing the opening alone during the October test. All prescribed one-day and three-day omissions retained the gain.

## Question

Would the same opening help the original network as much as the measured network? Does the registered transfer depend on a few exceptional days?

## Method

Take the single all-active three-inlet network using the published spans and beam widths, called braid0full_geometry. Use the originally derived approximately 1,500 m survey sections. On the same physical survey verify the exact midsection bisection at half that spacing. Both dimensions at 300 and 150 seconds. Keep the original Manning n of 0.026, the Veerse connection, the surveyed 2019 inundation data and the unchanged threshold and operator rule. The prior exploratory test failed when changing survey kernels together with grid spacing. Do not repeat that geometry change inside this numerical test.

Match three interior targets only on native ten-minute clocks where the exterior also reports. Drive all four models solely with measured Roompot Buiten from the first instant, scoring after 48 hours of spin-up. Include the last endpoint once. Withhold any window with exterior data missing in those first 48 hours, at its endpoint or with any exterior gap over 30 minutes. Require all original validation checks on site, units, fixed time offset and quality. No interpolation of target stages. Preserve both the paired readings and pairs where both report quality code 00.

Use the unchanged Eastern Scheldt native model and carrying the outside level inland as controls. Also repeat the old unchanged network with only the published opening changed. Compare all four models at each step with no time shift, site-specific correction or mean removal from the primary metric. Do not choose a new candidate after the measurements are opened.

Cross the two networks with three opening rules. The first two are current and the published span and beam geometry at the unchanged coefficient. The third uses the published 17,550 m² effective opening only once at unit coefficient. The last is a barred diagnostic because of its storm regression. Compare the error reduction for the changed network at each aperture and the aperture change at each network. Report the difference of differences, station RMS, modeled and measured principal lunar amplitudes and delays, and total volume exchanged. No linear attribution or additive gain is assumed.

Repeat the fixed candidate and two native controls with each one-day block omitted once and each contiguous three-day block omitted once. Compute changes in equal-site RMS on both quality panels without changing the simulated boundary. Compare flood and ebb evidence by the sign of the exterior stage change as a proxy, not direct velocity. Keep daily counts, differences and the full-period test. The 14 days are not statistically independent.

## Measured

Report effects at both 300 s and 150 s. Use complete native pairs on the same clocks as the transfer. For a robust advantage require the transfer to retain its ≥1 percent mean gain and no station more than 5 percent worse under every blocked omission against both native controls, or flag the dependence. Support lapses, numerical defects and evidence against the mechanism remain visible. No replacement candidate. These checks cannot overrule the primary acceptance rule.

## Results

The physical opening saved 2.91 cm on the old network and 15.99 cm on the new one. Holding the revised opening fixed, the network change saved 36.52 cm. The opening-by-network interaction was 13.08 cm.

At Marollegat the rising-stage error fell from 102.92 to 20.12 cm and the falling-stage error from 117.84 to 24.10 cm. These groups describe the direction of the exterior stage only.

All 26 blocked omissions cleared both original control comparisons at both steps and spacings on the two quality panels. The historical effective opening scored 6.95 cm on the new network but was a diagnostic. Spring could not be tested.

## Physics

Network changes include section support, volume and gauge locations. The comparison does not isolate a topology-only intervention.

## Prediction

The supported period passed the sensitivity checks. One season is absent.

## Decision

Keep the fixed candidate unchanged. Do not replace it with a lower-error diagnostic or infer performance during a closure.

## Limitations

These measurements can challenge a transfer of tidal hydraulics. Forecast skill needs the exterior level that was actually known at issue time. Reconstructing an observed boundary and holding every other parameter fixed does not establish that skill.

The survey stores many secondary branches in active sections rather than separate hydraulic paths. A single exterior head and a fixed opening law can be wrong. No closed-barrier or discharge validation is implied by an ordinary tidal replay.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the fixed candidate unchanged. Do not replace it with a lower-error diagnostic or infer performance during a closure.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/scheldt-mechanism-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/scheldt-mechanism-20261229.json)
