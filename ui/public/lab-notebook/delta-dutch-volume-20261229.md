# Can an unresolved connecting creek preserve measured storage without moving a levee?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-volume-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The connecting creek can limit exchange to roughly half the volume suggested by the floodable area alone.

## Question

The 20 m solver fails to connect nearly 70% of the low western tidal footprint. Can a compartment represent the connected part without inventing bathymetry?

## Method

Use the mapped contact to identify the 2 m four-connected pixels in the masked west parcel, sweeping up to +2.6 m. For each connected cell record its actual surface and its first stage of connection. Compare storage based on the full connected curve, the continuous rise above first connection alone, and a single contact through a narrow connector in the already represented reach. Check static volume errors against all earlier grids. Avoid an unexplained sudden drainage term. If support exists test a passive semi-implicit reservoir on all six original stage histories for aperture widths constrained by erosion and the measured distance from contact to the first unmapped water. Contrast a friction-controlled connector with a free opening and a restricted high-water contact. Report tidal volume and timing, not a conductivity skill score.

## Measured

Evaluate only geometry and continuity, on exactly the dated DWR survey and masks before interpreting station errors. Do not add a fine connected surface atop the coarse one. Horizontal uncertainty exceeds a pixel and unobserved beds remain unknown. Retain baseline if no supported width.

## Results

Averaging exchange as a share of the static capacity estimate across six starts gives 49.5% for a 10 m opening, 53.6% for 16 m and 54.7% for 20 m. Raising the 10 m contact to 1.50 m reduces that mean to 5.9%.

The 10 m, low-contact example on August 19 exchanges 1.90 million m³ by the half-exchange convention. The static curve would exchange 4.47 million. The cumulative numerical volume discrepancy is below 0.001 m³ in that case.

## Physics

A connected cell can be wet for only part of the tide. A narrow opening has a limited time to fill a large area and then drain it.

## Prediction

No available data constrain the unique inlet width or sill. The lag of the largest event is not a phase estimate across all tides.

## Decision

Keep this compartment as an alternative diagnostic. Do not overlay it on the explicit grid or infer a conductivity improvement.

## Limitations

A static capacity and an independent dynamic reservoir are distinct idealizations. The comparison excludes temperature, salinity and marsh subsurface storage.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-volume-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-volume-20261229.json)
