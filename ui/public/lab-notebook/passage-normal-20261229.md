# Does a signed discharge at a reopened slough give the right local Bay current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-normal-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The original-grid correction met every section discharge tolerance, yet the local launch current opposed the designated exchange in 23 of 150 cases.

## Question

Can the existing Bay correction preserve previous discharges and return a through-current at the right place across each newly open face?

## Method

Compare the prior open edges with the six additions using the unmodified fdmr_plugins.fvcom.correct.match_crossings on the full original working mesh and, when tractable, the two alternate resolutions. Use still Bay water at model mean level to isolate what the boundary adjustment itself contributes. This is a controlled stress of the operator. No field or NOAA current is inferred.

Map crossings exactly as in the current Bay driver. Retain legacy edge count, crossing order and assignments. On supported wet faces impose one channel at a time, positive and negative, with a constant through-flow equal to 0.25 m/s times the smaller wet face area. Also force simultaneous flows using the first 25 hourly times from the archived Sturgeon model, if supported, plus the original crossings. Unsupported legacy inputs are visible. Repeat the six additions alone if a pre-existing face lacks support.

Compute section-integrated error and off-target changes on all old contacts, maximum nodal speed, signed midpoint and one-sided velocities, wrong-direction fractions, area-weighted opposing flux and velocity near the projected launch point. Recheck single precision. Compare with the local unit-pulse velocity expected from discharge divided by wet area. Measure how much a new addition changes old joined discharges and where the largest shore velocity occurs.

## Measured

For a usable candidate require no old crossing assignments lost, all active targets within 0.0001 m³/s plus 0.00001 times absolute target, no wrong-way flow at an added launch point on isolated pulses and no wrong sign on more than 5% of an added face. Keep numerical and physical failures separate. A passage passing section flux alone does not establish parcel transfer.

## Results

Isolated positive and negative pulses gave the correct direction at every active release point and across the entire active face.

Across 25 simultaneous hourly states, the 31 section means passed on each grid. The original, full and shoreline-refined layouts had 23, 20 and 20 wrong launch directions respectively out of 150 each.

The first opening of 464 alone had 12 wrong signs on the original layout. At worst, opposing flow covered almost half of the face.

## Physics

The integrated transport constrains an opening’s mean. A parcel sees the local current near a bank, which can point the other way. This is a test of the operator under zero background current.

## Prediction

No gauge or aerial image gives the true current across these particular faces. A mixed current in nature can be real.

## Decision

Do not authorize a passage using only its section flux. Challenge the profile with nodal limits and localized circulation while keeping old discharges fixed.

## Limitations

Face-mean speed is a hydraulic scale for a numerical test, not an estuarine speed limit. Zero Bay currents deliberately omit tides, wind and pressure. Existing unassigned and dry crossings can legitimately block attempts.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not authorize a passage using only its section flux. Challenge the profile with nodal limits and localized circulation while keeping old discharges fixed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-normal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-normal-20261229.json)
