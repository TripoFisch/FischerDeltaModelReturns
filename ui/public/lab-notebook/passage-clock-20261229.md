# Does the regional exchange clock alter a short trip across a slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-clock-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The five-minute handoff made the steady trips appear 439 to 515 seconds late in both representations.

## Question

How much of the apparent transit error is a clock artifact at the first interface, especially around reversal?

## Method

Run the steady and reversal cases in the registered regional test without tuning either topology. Track first network presence and first return to the mesh at each exchange, the mesh outlet destination and the maximum mass discrepancy. For synthetic steady cases impose flow along the branch at 0.5 m/s, equal to 0.25 m/s times the smaller face’s area in volume terms. Set the network test area to carry that same volume. Test both signs. On turns reverse through zero at 600 seconds, with an equal and opposite linear ramp from 300 to 900 seconds. Keep the same waveform in backward travel with force reversed in physical time. Keep zero dispersion.

Use the time from normal setback divided by the assigned entrance speed as the first-contact reference. A reversing pulse returning to the same contact has reference time 1,200 seconds minus the first-contact time. Distinguish sampled return time and actual travel across the physical path. For each 300, 60 and 15 second clock record the difference from reference and the additional displacement that could follow an early return. Use the same sampling definition for both topologies.

## Measured

A delay exceeding the exchange period plus 60 seconds or systematic shift that changes a routing decision rules out a clock-independent interpretation. The full mass and destination requirements of the round-trip plan remain. Report narrower clocks even if coarse cases fail.

## Results

A 300-second exchange plus one internal minute allows 360 seconds. All 24 steady cases at that exchange failed. At 60 seconds the observed lag fell to 79–100 seconds, within the corresponding 120-second allowance.

At 15 seconds the steady lag was 19–28 seconds. The turning-current runs returned to the starting opening in every case. The largest apparent early return approached 299 seconds at the coarsest cadence.

All layouts retained unit mass throughout. Agreement between the two routing conventions does not remove delay from waiting for the receiving solver.

## Physics

Two transfer clocks and the sample interval contribute separately to the apparent travel time. The branch speed itself is held fixed.

## Prediction

The delay here is relative to a prescribed current waveform, with no field travel-time observation.

## Decision

Reject clock independence. Separate the internal event timestamp from the first visible regional return and challenge both with shorter calls.

## Limitations

Sampling first return can itself add one clock interval. No performance claim follows from a shorter exchange interval.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject clock independence. Separate the internal event timestamp from the first visible regional return and challenge both with shorter calls.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-clock-20261229.json)
