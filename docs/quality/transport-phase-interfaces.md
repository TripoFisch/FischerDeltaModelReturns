# Material phase at transport interfaces

A handoff must preserve more than total pollutant mass. Material attached to
suspended sediment must not become dissolved merely because it enters another
reach. This contract covers the existing parcel tracers; it does not establish
two-way hydraulic feedback or conservative ambient water, salt and heat budgets.

## Supported transfers

Network handoffs carry `Handed.bound` alongside carrier mass, time and
`Weathering`. The latter already contains origin, visit history and evolving
companion/weathering state. The receiving network keeps the bound flag and
requires its sediment-rate inputs at receipt: a positive settling velocity,
channel widths, hydraulics, bed mud and erosion fields. Dissolved parcels retain
the existing transport behavior without requiring sediment inputs.

Only suspended material is handed on. A bed parcel stays in its original reach
until the sediment calculation resuspends it. Missing scour inputs cannot lift
it or let it advect through a join. Receiving a suspended bound parcel sets
`on_bed = false`; this is not a transfer of bed inventory. Bedload transport and
continuing sorption/desorption are outside this change. The existing release
partition remains a one-time dissolved/bound split.

## Unsupported transfers are incomplete runs

The Bay/coast mesh tracer has no bound-sediment compartment or settling/scour
model. A bound network parcel therefore cannot enter that tracer as dissolved.
Likewise a receiving network without the required sediment inputs cannot claim
to simulate that parcel's bound transport.

`RegionBalance.unsupported_at_join` records this censored carrier mass in kg,
exactly once, and `accounted()` includes it. It is separate from `lost_at_join`,
which represents missing geometric connections. Censored mass is not physically
removed, deposited, safely exported or held at a simulated location; its later
fate is unknown, and it is not advanced after the unsupported transfer.

`transport_complete()` is false when either diagnostic is nonzero. Native
callers must check it before interpreting the run. Python and WebAssembly Region
step methods additionally raise an error when unsupported phase mass is present;
the diagnostic mass remains available for inspection. A true flag establishes
handoff completeness only, not model accuracy or adequate forcing coverage.

Current support is checked at receipt. It does not certify future sediment-input
coverage, and a ledger closed by censoring does not constitute a complete spill
forecast. Implementing mesh sediment transport requires its own verified
settling, resuspension, bed storage and phase-budget model, not weakening this
guard.

## Regression checks

The native compute tests cover:

- repeated network-to-network transfers of a release split half dissolved and
  half bound, preserving both phase masses, total mass and bounded record counts;
- a bound parcel entering and leaving a cut with its phase and origin intact;
- unsupported bound receipts leaving the receiving parcel inventory unchanged;
- bed material remaining immobile when scour inputs are absent;
- unsupported mesh/network receipts accounting for censored mass once, while
  the dissolved fraction continues normally.

Run `cargo test -p fdmr-compute`. Binding compilation also needs
`cargo check -p fdmr-wasm -p fdmr-py` in an environment with their dependencies.
