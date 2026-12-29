# Can moving banks reproduce both the peak and tail in Fischer’s flume?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-followup-moving-20261229.html) · Sherman Lake marsh transport and passage · 2026-12-29 · completed

The alternative steady estimate matched the flume arrival curves better than bulk in all six series. Explicit moving banks improved some peaks but lost on total pulse shape.

## Question

Do two positive speeds and a conservative exchange rate outperform both the single bulk dispersion law and the better steady estimate found in the pulse screen?

## Method

The first-mode stationary-water calculation sometimes required a negative mobile concentration to reconstruct the total. Avoid that inversion. Impose the measured normalized section history on both strips at entry. Keep the section mean speed and corrected lateral variance fixed. Give the near-bank water one quarter, one half or three quarters of the mean speed and obtain the core speed and area fractions by the first two moments. Include the stationary limit analytically.

Propagate both concentrations through constant positive exchange using an exact two-state spatial transfer in frequency space. Let the gap relax on the symmetric lateral diffusion time. Retain bed spreading as an independent inverse-Gaussian time change sharing the mean section speed. Compare the corresponding long-time approximation and the original two stronger controls. Use no fitting. Check both conditional maps in the only three-distance group, 3400, separately.

Retain the original first-to-last six development series, time refinements, probe signs, mass, positivity, wrap and distance rules. Document measured centroid and velocity dependence. Requiring the same entrance concentration on both strips changes the interpretation of the upstream probe signal. Compare outlet signs only.

## Measured

Require all six curves to be nonnegative to 10⁻¹¹ per second, mass and early-arrival error below one part per million, grid doubling to change the distance by less than 0.01 s, and both last-transect probe contrasts correct in at least four cases. Require lower median cumulative distance, four or more paired wins, and no worse median absolute peak-time error against each of bulk, symmetric steady and the corresponding long-time approximation. No selection on one favorable series.

## Results

All six pulse histories passed numerical checks at each of five settings. The two shorter transfers in series 3400 also passed. The steady variance-based estimate scored 1.15 seconds in median cumulative timing distance, against 1.80 seconds for bulk and 1.26 seconds for the earlier symmetric steady reference. It beat those laws in six and five series respectively.

With bank speed one half the mean, median absolute peak error was 1.0 second against 5.5 seconds for the new steady estimate. Median distance rose to 2.38 seconds and no case beat the new steady reference on that metric.

The three-quarter-speed bank recovered both probe signs in all six series but missed the peak by a median 12.5 seconds. The steady reference beat all moving alternatives on both shorter 3400 transfers.

## Physics

Conservative exchange with equal input concentration resolved the negative-tail failure. The steady estimate cannot reproduce a distinct bank signal. This is a laboratory consistency test.

## Prediction

The six series are reused, include different injections and rely partly on tracer-derived speeds. A field transport improvement has not been established.

## Decision

Do not adopt a moving-bank rule. Carry the steady variance estimate into an independent physical test with directly measured velocity variance. No change to Sherman Lake parameters.

## Limitations

The runs use different injections and partly tracer-derived mean velocities. The six previously examined rough-bank series constitute an explanatory follow-up. The bank speeds are a sensitivity range and are not measured inlet profiles. No field coefficient changes.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records hashes for the public donor files and six private water archives. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not adopt a moving-bank rule. Carry the steady variance estimate into an independent physical test with directly measured velocity variance. No change to Sherman Lake parameters.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-followup-moving-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-followup-moving-20261229.json)
