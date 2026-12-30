# Does a mapped waterway meet the failure when a static polygon misses it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-bank-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The USGS water boundary comes within 13 m of the recorded failure. The 2 km gap was specific to using the display polygons alone.

## Question

Which Mokelumne water geometry is supported near the 1986 land-side slip?

## Method

The static polygon test placed the nearest water more than two kilometres from the DWR incident. Retain that adverse result. Check OpenStreetMap waterway lines as a separate source, the mapped Sturgeon river elements and USGS hydrography. If no current exterior polygon reaches the site, keep any local cross section explicitly provisional. Check present-day elevation along each transect using the same 3DEP raster as the terrain experiment.

## Measured

Record distance between incident and nearest exterior location per source, centerline differences and possible crest elevation. Compare the ground-side low cells to the fixed model entrance and confirm whether making all low land connected would short-circuit a local ridge.

## Results

At the district 348 incident, the nearest USGS river edge was 12.6 m away. The named USGS Mokelumne line was 23.6 m away and the display stream line was 26.0 m away. The permanent display polygon was 2,054 m away.

Present terrain along the direct lines from the nearby river edge and centre lines to the nearest active ground rose to 6.31 to 7.44 m. The minimum four-neighbour land route from the nearest mapped water pixel crossed about 7.19 m.

The published ground centre remains about 767 m away. A low connection spanning this whole gap would bypass surveyed high ground.

## Physics

Mapped river water is close to the historical failure. A real levee and the missing strip of dry ground separate that water from the modeled low interior.

## Prediction

Historical diagnostic only. No prospective skill comparison or public score change.

## Decision

Use the named hydrography and a surveyed intervening strip for a future historical opening test. Do not lower or remove the intact bank.

## Limitations

These present-day profiles depend on pixel size and the historic point accuracy. A short line to a stream cannot identify the original channel bed or a former breach section.

The analysis used the published 2.1.4 cell centres. Its constant longitude scale differs from the terrain builder's face coordinates. No protected observations were opened.

## Reproduction

Run survey.py and bank.py after the terrain controls. Verify the named USGS river independently of the former static polygon.

The replay guide lists source URLs and commands. The verification receipt covers twelve reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-bank-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-event-bank-20261230.json)
