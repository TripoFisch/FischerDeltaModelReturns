# Can a connected west marsh be represented without borrowing the whole pond?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-grid-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A 20 m grid improves the terrain representation, yet still misses connected storage.

## Question

Open water and flooded terrain beyond the represented channel are connected through a small number of narrow paths. A cell-mean bed can erase exactly those paths.

## Method

At the western parcel, bound active surface with a 20 m and a 40 m grid after overlap removal. Test connected tidal networks with median height and lower quartile height. Pin openings to a measured channel outside the width mask. No cuts across high levees. Measure the equivalent tidal storage at fixed stages against the fine connected surface. Track empty cells, coalescence and disconnected areas. No hydraulic use without a physically supported connection. Prioritize a grid by agreement with mapped water surfaces only, before flow and salinity outcomes.

## Measured

This is a diagnostic only. No deployment or validation claim from a surface survey. Keep acquisition dates, datum, alignment and uncertainty explicit. Preserve known stations and flow controls.

## Results

With median cell elevation the combined discrepancy in area and volume relative to the fine connected map falls from about 0.327 at 40 m to 0.203 at 20 m. The coarser lower-quartile run gives about 0.330.

The comparison keeps previously represented water out of the mask. It does not count the whole borrow pond as newly available storage.

## Physics

Coarsening can disconnect a narrow creek or create excess wet surface. Simply choosing a lower bed for every cell changes both.

## Prediction

No station score was used to rank the grids.

## Decision

Keep the 20 m median scenario as a conditional pilot. Test additional grid scales and cell shifts.

## Limitations

The reference is the fine topographic connectivity calculation. It is not a measured water volume or proof of tide transfer.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-grid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-grid-20261229.json)
