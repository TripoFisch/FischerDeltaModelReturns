# Do the digital banks actually include the five 2021 breaches?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-cut-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The 10 m water classification cannot establish the five openings reported for November 2021.

## Question

None of the tightly cropped flood fills reached any separate wetland pixels. Is the cropped path excluding the water, or does the terrain or optical mask still seal a real opening?

## Method

Trace unrestricted four- and eight-neighbor connected paths within the aerial crop, compare with a ten-meter denoise closing and the conservative first mask. Mark opening centerlines at the Gilbert entry, Marsh Creek and deep borrow pool from the high resolution 2022 image. Trace the minimum flood elevation to each interior area, plot registered mask and terrain at the openings and record which are unresolved. Include visibly dry land as a negative control and the Dutch Slough channel as an open-water control. Identify conflicts with source acquisition date, line buffers and widths.

## Measured

A bridging filter and diagonal contact alone do not verify a connection. Require evidence independent of the 10 m grid and a comparison with named model water. Do not cut through a real berm, represent the same pond twice or interpret optical silence as dry land. Survey only.

## Results

A seed on open Dutch Slough connects to the western river and the deep mouth but finds no connected area in the separate western, eastern or borrow masks in the strict positive-water test.

The aerial marks, neighbor rules and gap tests identify places to check against higher resolution elevation. They do not supply a sill depth.

## Physics

A vegetation-covered path or narrow cut may be smaller than a pixel. A diagonal touch need not pass water.

## Prediction

A failed path search cannot justify treating the restoration as sealed.

## Decision

Do not erode a digital levee simply to obtain a connection. Check a newer elevation surface.

## Limitations

The public restoration description gives the number of breaches. A complete as-built survey and water-level history are missing.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-cut-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-cut-20261229.json)
