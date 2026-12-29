# Can the geometry of the Moon and Sun replace unresolved short-window harmonics?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-sky-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Computing the changing Moon and Sun geometry reduced two-layer current error at all six well-sampled launches.

## Question

A fortnight cannot separate every astronomical tide. Does computing the known astronomical forcing at each quarter hour improve the next fortnight?

## Method

Compute low-precision geocentric positions from the published Schlyter elements and lunar perturbation terms, using a uniform UTC sidereal rotation and inverse-cube distance. Form degree-two diurnal and semidiurnal complex drivers from equatorial direction vectors. Fit independent prelaunch gains for lunar and solar bands, or fix a shared transfer using a 0.46 solar-to-lunar equilibrium scale. Use two further alternatives with quadratic shallow-water terms or the earlier M4 term. Do not fit any orbital element.

Forecast the measured current pair and salt difference from the real and imaginary drivers and an intercept. Include forecasts of mean flow with the earlier current-memory shear. Test daily samples, days 1–5 and 1–14 against lunar, memory and hold controls. Report matrix condition, synthetic recovery and the geometry range.

## Measured

A credible replacement must improve overall and every paired current issue, both flow directions and weeks. Keep the causal pressure-profile and analog results separate. Preserve condition numbers and adverse salt response.

## Results

Mean issue RMS for seven harmonic bands was 20.84 cm/s. Separate local lunar and solar responses lowered it to 14.57 and adding their shallow-water products lowered it to 13.35. Days 1–5 improved from 17.42 to 12.49 and days 8–14 from 21.50 to 13.48.

On 282 shared turns into flood the mean absolute error fell from 27.82 to 14.77 minutes. On 305 shared turns into ebb it fell from 23.13 to 22.82. Winter ebb worsened at Bay Point from 20.40 to 27.09 minutes.

All three Bay Point conductivity difference errors beat seven harmonics. Toland in August 2021 worsened from 995 to 1,033 µS/cm. The synthetic signal recovered within the test tolerance.

## Physics

Orbital timing supplies the evolving astronomical envelope without separately estimating every nearby constituent from a short record. The fitted local admittance can contain river and weather effects.

## Prediction

A large current improvement holds in these development periods. Several directional misses and a salt loss remain.

## Decision

Carry the astronomical driver forward. Test the winter ebb and local distortion before considering operational use.

## Limitations

This is a low-order astronomical driver with a locally learned transfer function. It is not an ephemeris service or a pure tide prediction independent of the river observations.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry the astronomical driver forward. Test the winter ebb and local distortion before considering operational use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-sky-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-sky-20261229.json)
