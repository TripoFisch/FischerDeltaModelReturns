# What happens after the certified release velocity?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/crossclock-travel-20261229.html) · Travel across a moving tidal interface · 2026-12-29 · completed

The restored openings passed the five-minute first-cell travel checks when both bracketing times were available.

## Question

Will the mapped point escape to the correct side under time-dependent forcing?

## Method

Probe every admissible start on the six mapped faces. For a discharge into the Bay, integrate forward from the opening. For water leaving the Bay, integrate backward. Use the appropriate neighbouring archive frame for each and report unavailable end states. Initialize at the original physical axis and compare the previous certified setback, nominal 1 mm minimum and face centre. Repeat with velocity and transport interpolation. Stop at first exit from the source triangle and distinguish return through the starting face from crossing another side.

Record normal distance after 1, 7.5, 30 and 300 seconds, or the earlier exit. Compare a fourth-order trajectory to a halved step with the same initial state and record reversed signs of imposed flow before any return. Repeat a subset with an independent adaptive integration or exact manufactured solution. Restrict direction conclusions to times before the first flow reversal. A return afterwards can be physical.

## Measured

For advancing a launch rule require no wrong direction at 1 s and 7.5 s without reversed discharge. Require consistent source-face exit classification at half steps and maximum 1 mm positional difference over paths remaining inside the element. Keep all later turns and every failure.

## Results

Of 4,572 nominal positions, 24 were unsupported at the time boundaries. All 4,548 supported starts on the continuous corrected field with the certified setback entered in the intended direction. All 20 returns through the opening occurred after the imposed flow reversed.

Halving the time step changed no exit classification and moved paired resident samples by less than a micrometre. The original minimum setback retained one initial velocity of the wrong sign. It had recovered by the one-second check.

The independent uniform reverse-flow example passed the 90-second slack and 180-second return tests. Forward and backward analytic displacements agreed to within 10⁻⁹ m.

## Physics

The first-cell motion checks the actual time-dependent numerical field. It does not continue onto adjacent triangles or simulate channel-side mixing.

## Prediction

Good entry behaviour alone does not establish a more accurate tracer forecast. Less conservative time blends also passed many track checks.

## Decision

Preserve the continuous correction and guarded setback for research. No release change.

## Limitations

The first-cell path experiment stops when a path leaves its source triangle. It does not include a validated full-Bay trajectory, a channel-side residence process or mass-weighted tracer concentration.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the continuous correction and guarded setback for research. No release change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/crossclock-travel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/crossclock-travel-20261229.json)
