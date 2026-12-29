# Is the restored tidal area low enough to flood during these replays?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-elevation-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The reconstructed tide spans the elevation at which the western parcel expands quickly.

## Question

The recovered area responds sharply from 1.0 to 1.5 m NAVD88. Does this level occur on the original water clock, and where does the active marsh sit?

## Method

Extract channel 274 stage and velocity through six unchanged simulations and check the datum used by the input version. Use both ends and the mapped mouth coordinate. Compute the connected water prism and range versus the full bank area, and the fraction sensitive to a 0.1 m level offset. Check opening widths in the higher resolution image. Never add an isolated or already modeled area.

## Measured

This is a diagnostic only. No deployment or validation claim from a surface survey. Keep acquisition dates, datum, alignment and uncertainty explicit. Preserve known stations and flow controls.

## Results

Across the six starts the western stage spans about 0.71 to 2.52 m in the working datum. At the nominal levels the mean mapped storage range is 464,762 m³ per start.

A 0.1 m downward level offset yields a mean range of 408,645 m³. A 0.1 m upward offset gives 523,584 m³. The corresponding cumulative half-exchanges are 5.28, 6.33 and 7.42 million m³.

## Physics

A small datum error would change the implied water volume materially. The static parcel follows river stage instantly and therefore omits inlet friction.

## Prediction

These are available capacities under modeled levels, not measured marsh flows.

## Decision

Carry stage uncertainty into a resistance and connectivity test. Do not apply a fitted elevation shift.

## Limitations

No colocated independent marsh stage, sill section or point velocity verifies these modeled elevations. The 0.1 m offset is a sensitivity assumption.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-elevation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-elevation-20261229.json)
