# What happens after the certified release velocity?

Will the mapped point escape to the correct side under time-dependent forcing?

## Design

Probe every admissible start on the six mapped faces. For a discharge into the Bay, integrate forward from the opening. For water leaving the Bay, integrate backward. Use the appropriate neighbouring archive frame for each and report unavailable end states. Initialize at the original physical axis and compare the previous certified setback, nominal 1 mm minimum and face centre. Repeat with velocity and transport interpolation. Stop at first exit from the source triangle and distinguish return through the starting face from crossing another side.

Record normal distance after 1, 7.5, 30 and 300 seconds, or the earlier exit. Compare a fourth-order trajectory to a halved step with the same initial state and record reversed signs of imposed flow before any return. Repeat a subset with an independent adaptive integration or exact manufactured solution. Restrict direction conclusions to times before the first flow reversal. A return afterwards can be physical.

## Evidence and decision

For advancing a launch rule require no wrong direction at 1 s and 7.5 s without reversed discharge. Require consistent source-face exit classification at half steps and maximum 1 mm positional difference over paths remaining inside the element. Keep all later turns and every failure.

## Calendar and protection

The inputs are the six mapped trial openings and 25 original contacts from the prior interface test. Preserve all geometry, discharge series, forcing and endpoint solutions. Use the original mild day then the stronger original, sleeve and full survey grids separately. Retain each native frame interval and report spacing explicitly. All examples are previously studied input scenarios. No new measurements, external requests, 2025, C97, product changes or release. Use one CPU and 3 GiB on the local Proxmox guest.

## Limits

The first-cell path experiment stops when a path leaves its source triangle. It does not include a validated full-Bay trajectory, a channel-side residence process or mass-weighted tracer concentration.
