# Where can a marsh store water without counting the same water twice?

Can we partition existing channel volume using independent map and elevation evidence, preserving every water ledger?

## Design

Reproduce the archived 10-channel Sherman Lake hydraulic inventory from the six unchanged water histories, retaining all five exterior faces and five internal junctions. Compare flow summaries, daily exchange and initial state against the existing records. Close single-precision rounding by minimum-norm correction subject to each reach’s volume change and all junction balances. Do not modify a water file.

Use both archived Sentinel classifications and the DWR 10 m elevation survey along the model axes. Flag reaches with less than 60% persistent positive classified water and a 90th percentile bed elevation above zero for seasonal-fringe tests. Use completely mapped 283 and 299 as no-fringe controls. Preserve any disagreement with bed or aerial appearance.

Partition the existing volume, never add a second lake. Compare one complete tidal excursion in modeled volume to its minimum on each issue, a persistent side fraction based on image interruptions limited by the modeled annual-span volume difference within each case, and a deliberately extreme unmasked variant. Retain all six dates independently. Use the min and max as a retrospective bracket only.

## Evidence and decision

Recover all earlier summary values and nonnegative wet volumes on all six dates. Require active volume above zero, closure better than 10⁻⁶ relative, no omitted link or changed non-negligible flow sign. Treat a mismatch as a support failure. The purpose of an image is to identify a type of reach, not hydraulic area.

## Calendar and protection

Use only the six already examined development reconstructions, 19 August, 3 September, 3 and 18 October, 2 November at 08 UTC and 19 November at 12 UTC in 2026. The first five have 336 hours and the last 332. Preserve issue cutoffs and withheld periods. Static 2025 land and water survey evidence was already reviewed separately. It supplies no observation target. No new 2025, C97 or holdout data. No external fetches. No operations changed. Use the existing source revision ff65dbf725efdc0de619ea33758be256a3dae82b, record input and method identities, and run offline on one CPU of the local Proxmox guest with a 3 GiB memory ceiling.

## Limits

The reference vertical datum need not be shared by the grid and model. Only the morphology diagnosis uses the terrain. No color-derived slope, speed or salinity is inferred.
