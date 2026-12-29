# Does the regional exchange clock alter a short trip across a slough?

How much of the apparent transit error is a clock artifact at the first interface, especially around reversal?

## Design

Run the steady and reversal cases in the registered regional test without tuning either topology. Track first network presence and first return to the mesh at each exchange, the mesh outlet destination and the maximum mass discrepancy. For synthetic steady cases impose flow along the branch at 0.5 m/s, equal to 0.25 m/s times the smaller face’s area in volume terms. Set the network test area to carry that same volume. Test both signs. On turns reverse through zero at 600 seconds, with an equal and opposite linear ramp from 300 to 900 seconds. Keep the same waveform in backward travel with force reversed in physical time. Keep zero dispersion.

Use the time from normal setback divided by the assigned entrance speed as the first-contact reference. A reversing pulse returning to the same contact has reference time 1,200 seconds minus the first-contact time. Distinguish sampled return time and actual travel across the physical path. For each 300, 60 and 15 second clock record the difference from reference and the additional displacement that could follow an early return. Use the same sampling definition for both topologies.

## Evidence and decision

A delay exceeding the exchange period plus 60 seconds or systematic shift that changes a routing decision rules out a clock-independent interpretation. The full mass and destination requirements of the round-trip plan remain. Report narrower clocks even if coarse cases fail.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

Sampling first return can itself add one clock interval. No performance claim follows from a shorter exchange interval.
