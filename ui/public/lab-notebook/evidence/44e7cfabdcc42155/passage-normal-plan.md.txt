# Does a signed discharge at a reopened slough give the right local Bay current?

Can the existing Bay correction preserve previous discharges and return a through-current at the right place across each newly open face?

## Design

Compare the prior open edges with the six additions using the unmodified fdmr_plugins.fvcom.correct.match_crossings on the full original working mesh and, when tractable, the two alternate resolutions. Use still Bay water at model mean level to isolate what the boundary adjustment itself contributes. This is a controlled stress of the operator. No field or NOAA current is inferred.

Map crossings exactly as in the current Bay driver. Retain legacy edge count, crossing order and assignments. On supported wet faces impose one channel at a time, positive and negative, with a constant through-flow equal to 0.25 m/s times the smaller wet face area. Also force simultaneous flows using the first 25 hourly times from the archived Sturgeon model, if supported, plus the original crossings. Unsupported legacy inputs are visible. Repeat the six additions alone if a pre-existing face lacks support.

Compute section-integrated error and off-target changes on all old contacts, maximum nodal speed, signed midpoint and one-sided velocities, wrong-direction fractions, area-weighted opposing flux and velocity near the projected launch point. Recheck single precision. Compare with the local unit-pulse velocity expected from discharge divided by wet area. Measure how much a new addition changes old joined discharges and where the largest shore velocity occurs.

## Evidence and decision

For a usable candidate require no old crossing assignments lost, all active targets within 0.0001 m³/s plus 0.00001 times absolute target, no wrong-way flow at an added launch point on isolated pulses and no wrong sign on more than 5% of an added face. Keep numerical and physical failures separate. A passage passing section flux alone does not establish parcel transfer.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

Face-mean speed is a hydraulic scale for a numerical test, not an estuarine speed limit. Zero Bay currents deliberately omit tides, wind and pressure. Existing unassigned and dry crossings can legitimately block attempts.
