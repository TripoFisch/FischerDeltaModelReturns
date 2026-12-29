# Does the tide change how strongly daily heating reaches the bed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-tidalheating-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A tide-dependent solar response reduced held-out error by 0.63%. Daily-range modulation did not help.

## Question

Could thermal advection change the solar response over a repeating tide and explain part of the remaining water-temperature error?

## Method

After the first 2016 heat tests and before unsealing 2017, test a departure from additive periodicity. Begin with the registered mixed 48 hour relaxation. Separately allow daily solar mixing to vary with the inferred local semidiurnal thermal cycle. Use the two 24 hour harmonic terms times a 12.420601 hour wave normalized on pre-launch coefficients. Test both the wave and its quarter-cycle shift as interactions.

The products can imitate unrelated astronomical constituents and slow trends. Estimate only the interaction correction to the prelaunch residual, solving a ridge projection after removing the mean of the two columns. Use regularization 0.05 or 0.5 times the number of observations and hold the coefficients for the replay. Also try one distinct weather-mediated mechanism. Modulate the fitted 24 hour solar component by each predicted day’s range of air temperature divided by the forecast-median daily range, limiting the ratio to 0.5–1.5. Apply half or all of that range change.

Use the original masks and clocks. No depth, current direction or cloud measurement can be inferred from these regressions. The weather-mediated method uses complete day bins from the one forecast cycle. Do not use an observed daily range after launch.

## Measured

Keep local and weather-assisted selections separate. Apply the same acceptance criteria as the atmospheric reference study against mixed_relax. Archive all tests. Label nonqualifying low-error methods descriptive only.

## Results

The solar response aligned with the local semidiurnal thermal phase and weaker regularization won in development, 0.806°C against 0.818°C for the additive fit.

Its later improvement remained below the 5% requirement and one issue was slightly worse. Absolute exposure error did fall from 258.5 to 247.0 degree-hours.

Daily air-range modulation did not qualify on either prescribed strength. The descriptive half-strength contrast worsened held-out pooled error by 0.05%.

## Physics

Wave products can absorb nearby frequencies or unrepresented mixing. The modest effect cannot identify a tidal mixing process.

## Prediction

No hypothesis in this group met the fixed acceptance rules.

## Decision

Do not add the interaction terms to the local predictor. Direct gate, depth and mixing evidence would make a new trial more informative.

## Limitations

Two July training windows cannot identify nonlinear tidal currents. A change in solar heating, a change in the weather model grid or an unmodeled constituent could give the same signature.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not add the interaction terms to the local predictor. Direct gate, depth and mixing evidence would make a new trial more informative.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-tidalheating-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-tidalheating-20261229.json)
