# Can outlet and pump assumptions explain the unobserved dilution?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-boundaries-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Unresolved supply becomes material late in the fortnight. It cannot be assigned to one pump or gate.

## Question

Labels of missing water include junction storage and gate operations as well as open boundaries.

## Method

Report exact origin of every untracked contribution in the reverse-label calculation by time and node support. Separate the known western gate routes from other external sources. Cross-check signs with source schedules and aerial maps where the node assignment can be proven. Identify any leakage or artificial short circuit in the analysis operator.

## Measured

Keep the modeled advective approximation separate from a transport solution with dispersion. No direct calibration of forcings to the two local gauges. No attribution when control logs are absent.

## Results

The mean fraction entering from outside the tracked carrier grows to 15.0% at Cygnus and 13.5% at Sunrise on day 14. Node 361 accounts for 6.6 and 4.2 percentage points respectively.

At Sunrise the largest earlier entry on day three is node 389, about 3.2 percentage points. At Cygnus the largest identified entry is node 443, about 0.8 percentage points. The first day at each site is almost entirely explained by the initial inventory.

## Physics

Untracked return from connected pools, external supplies and small flow reconciliations enter as unlabeled water. The operator distinguishes attachment points without identifying an operating structure.

## Prediction

No independent observation ties a missing fraction to pump operation.

## Decision

Retain the unreconciled term. Do not replace it with zero-salinity pumping or alter a gate from these adjoint weights.

## Limitations

No measured operating record was available for the affected structures. A model junction can contribute for several reasons.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-boundaries-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-boundaries-20261229.json)
