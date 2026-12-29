# What if the surge barrier used the warning hours before the peak?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/zeeland-notice-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Storm Pia’s warning helped only with appropriate hydraulic pathways. Closing abruptly after a warning worsened the old graph while improving the revised graph.

## Question

Does replacing an instantaneous measured-stage response with a forecast-informed reconstruction resolve the remaining Storm Pia water-level error on the new graph?

## Method

The historical warning test on the old graph used a three-hour lead. Repeat that exact lead with the new 2019 surveyed braid, and separate timing from opening geometry. Use all three openings on both the unchanged graph and the complete all-active braid. Do not alter the default trigger in any previous comparison. Use the historical reported Roompot warning in RWS Stormvloedrapport SR101 section 6.2 and the reported first-event target for Stavenisse. The actual actuator log is missing. Keep this as an event reconstruction only.

First compare the current observed trigger with that same advance warning and an instantaneous seal. Second represent the reported 75 minutes of closure by reducing each effective width linearly from the same advance time. Third, attempt to infer an earlier response from the published first-event storage target and a tide estimated solely from pre-alert exterior measurements plus the warning. Freeze its future-boundary approximation and response search before any new score. Keep legacy and revised hydraulic cases separate. Do not route a measured interior stage into any controller. Keep re-opening by modeled equal head and the original one-hour minimum. Distinguish assumptions about alert validity from observations.

Use the previous Pia initialization, observations, exact ten-minute station clocks and 300 and 150 s steps. Pair results directly at both quality levels. Compare all six geometry and network combinations including their original trigger runs. Report basin closure start, sealed and reopening times, leakage, work, volume and pressure. Show the complete event and the fixed reference closure interval as well as the new closed-state error with explicit sample counts.

## Measured

The event is development only and does not change the preselected treatment rules. Require lower average and individual RMS than the published native control in the fully paired and 00 quality scores at both time steps for a narrative improvement. Require a single completed closure without leakage, adverse pressure work, storage budget failure, implausible initial forcing or interior feedback. Report contradictory crest heights, failed schedules and alternative lead assumptions openly. Never treat these approximations as real operator actions.

## Results

The original network with its original opening changed from 49.14 to 62.31 cm in the warning-only reconstruction. A gradual closing improved that value to 44.96 cm.

The three-inlet network with historical effective area improved from 34.74 to 12.48 cm under the warning. Gradual motion gave 19.94 cm. Using the reconstructed +1 m first-crest target gave 11.79 cm and 11.80 cm at half step.

Over the fixed original closure interval, the latter treatment reduced the error from 99.80 to 21.90 cm using the same exact gauge clocks.

## Physics

Operating times are scenarios reconstructed from public reports without a measured gate-motion series.

## Prediction

One known storm and a measured exterior permit diagnosis only.

## Decision

Retain the geometry-by-operation interaction for study. Withhold changes to the operational controller and keep the timing trials outside validation selection.

## Limitations

An issued peak prediction is insufficient to establish an exact gate timeline. The reported approximate duration does not determine the effective wet area over time. This is a retrospective explanation test only, with no operational gate guidance.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the geometry-by-operation interaction for study. Withhold changes to the operational controller and keep the timing trials outside validation selection.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/zeeland-notice-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/zeeland-notice-20261229.json)
