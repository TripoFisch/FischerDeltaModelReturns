# Can the geometry of the Moon and Sun replace unresolved short-window harmonics?

A fortnight cannot separate every astronomical tide. Does computing the known astronomical forcing at each quarter hour improve the next fortnight?

## Design

Compute low-precision geocentric positions from the published Schlyter elements and lunar perturbation terms, using a uniform UTC sidereal rotation and inverse-cube distance. Form degree-two diurnal and semidiurnal complex drivers from equatorial direction vectors. Fit independent prelaunch gains for lunar and solar bands, or fix a shared transfer using a 0.46 solar-to-lunar equilibrium scale. Use two further alternatives with quadratic shallow-water terms or the earlier M4 term. Do not fit any orbital element.

Forecast the measured current pair and salt difference from the real and imaginary drivers and an intercept. Include forecasts of mean flow with the earlier current-memory shear. Test daily samples, days 1–5 and 1–14 against lunar, memory and hold controls. Report matrix condition, synthetic recovery and the geometry range.

## Evidence and decision

A credible replacement must improve overall and every paired current issue, both flow directions and weeks. Keep the causal pressure-profile and analog results separate. Preserve condition numbers and adverse salt response.

## Calendar and protection

Source 6309a0b3d07a467502d90a16276b7fcfcb024f0d. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Up to two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests or deployment. Forecast issue 00 UTC on day 15 with inputs ending strictly earlier. These replays use revised historic archives and cannot establish as-issued availability. Each historical season has appeared in earlier diagnostic work.

## Limits

This is a low-order astronomical driver with a locally learned transfer function. It is not an ephemeris service or a pure tide prediction independent of the river observations.
