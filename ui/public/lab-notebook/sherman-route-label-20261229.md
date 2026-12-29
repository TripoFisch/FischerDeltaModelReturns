# Does Sacramento water reach the Antioch bank, or turn back first?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-route-label-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Resolving travel distance makes far more water return to the side it entered. Instant mixing overstates the two-way exchange.

## Question

Bulk exchange can hide water circulating back to the same side of a junction. A conservative source label can separate residence from one-way passage.

## Method

Trace a passive source label on fixed wet volumes and signed fluxes. Compare instantaneous mixing against travel resolved through contiguous channel volume. At each outlet account separately for returned water, alternate exits and residual storage. Never use subsequent station observations as input. Check hydraulic sign consistency, label bounds and conservation. Preserve all existing whole-system flow and salt scores.

## Measured

Require finite fractional content in [0,1] within 1e-8, a closed label budget within 1e-6 relative and valid direction-dependent water inventory. If missing sources or aggregate faces prevent closure, limit conclusions and diagnose the discrepancy. These labels alone cannot qualify a new solver.

## Results

With one mixed compartment per channel, 63.5–65.9% of Sacramento inflow exited back to the Sacramento side in the same run. With twice the model resolution the range was about 82.5–87.7%.

At twice the resolution the gross Sacramento contribution leaving through the two Donlon mouths was 8.69–11.28 m³/s. The reverse contribution was 1.15–4.90 m³/s. The one-compartment estimate of the first quantity was 13.66–15.67 m³/s.

The maximum relative label budget error was below 6.4 × 10⁻¹⁵. The worst departure from a sum of one was below 2.9 × 10⁻¹⁵. The calculation also accounts for initial water leaving and labeled water still in storage.

## Physics

Water origin depends on the distance traveled before the tide reverses. The label ledger distinguishes short return paths from complete passage.

## Prediction

No conductivity values enter this experiment. A change in the label fraction is not an improvement against a sensor or DSM2.

## Decision

Retain the three-resolution diagnostic. Test ordered transport and separation at the junction against real conductivity readings.

## Limitations

The labels indicate the most recent entry into this domain. They discard provenance after exit. Differences persist between the finer grids and there is no independent dye-tracer validation.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-route-label-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-route-label-20261229.json)
