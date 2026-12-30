# When did the survey see water over Woodland?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-lidartime-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Two laser passes measured a flooded surface during a high station reading on 12 March 2019.

## Question

Can flight time and class-9 water returns tie the published flat surface to a specific flood stage?

## Method

Read the source laser point GPS time encoding and file header conventions on the three western source tiles already acquired. Compute acquisition dates only if the time definition and survey window are unambiguous. Keep the same projected reference and exclude withheld returns. Separate flight strips and time support. A class-9 return marks a point classified as water, never bare earth or measured bathymetry.

Only if the flight was in an already-open January through May 2019 interval, compare nearby historical CDEC event stage on the standard and alternate clock interpretations, requiring bracketing support within 30 minutes, blank flags and known datum. Do not query a new gauge or period. Do not query the rate-limited USGS service. If the date is outside the approved window, or no datum can be supported, report timing only and stop.

Use strips with at least 100 labelled water returns. Report robust median, central range, overlap with the mapped shelf and spatial consistency across strips. Check for constant returned heights indicating possible synthetic flattening. A mismatch can reflect survey dates, classification, roughness, changing channel levels, or a datum error.

## Measured

Require multiple overlaps and physically varying, unwithheld water targets for a diagnostic comparison. Report any failed linkage and do not infer a ground elevation or a new flood mechanism from the water return alone.

## Results

The adjusted GPS timestamps inside the footprint span 16:34 to 16:44 UTC. The two strips contain 301,739 and 17,673 unwithheld water-class returns on the plateau.

Median return heights were 7.33 and 7.29 m NAVD88. The station gave about 7.848 m on the standard clock, 0.518 and 0.558 m higher. Seasonal time changed the station estimate by less than 6 mm.

Over 308 common ten-metre cells the two strip averages differ by a median absolute 2.1 cm. Both strips contain many distinct heights rather than one edited constant.

## Physics

The station discrepancy is much larger than the difference between strips on shared cells. A point stage and a broad western floodplain sample can describe different water levels.

## Prediction

This is a measurement comparison during a single flood. It supplies neither the effective depth nor a dry survey.

## Decision

Test spatial structure and proximity before inferring an instrument error.

## Limitations

Laser classification can be assigned during data editing. Stage at one point may differ from stage in adjoining fields. Historical sensor captures are outside any forecast use.

Both strips are from one survey. Class labels may include bridge surfaces and disturbed water. The state reference remains conditional.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:08:52.250933+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-lidartime-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-lidartime-20261230.json)
