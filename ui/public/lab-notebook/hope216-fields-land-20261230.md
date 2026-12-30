# Does a mapped agricultural boundary follow the 370 m line?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-land-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The water line falls within ten metres of the same field division across four crop maps.

## Question

Do pre-event California crop polygons separate the two sides of the largest missed-water patch, or does the line more likely lie inside one field?

## Method

Use DWR crop map service vintages 2020 through 2022 as pre-event land conditions and 2023 only as a same-year retrospective check. Record publication timing and exclude parcel ownership or unrelated attributes. Request intersecting official polygons in the same projection plus 600 m on all sides to distinguish a true edge from image truncation. Exclude invalid geometry and overlaps from pair classifications.

The line was fixed by the earlier largest missed patch. Sample at ten-metre intervals along it and pair the 30 m strips equally. Record distances to boundaries, the classes on the two sides, same- versus different-polygon fractions at 10, 30 and 100 m and the share within 10 and 20 m of any boundary. Compare parallel offsets from minus to plus 500 m at 10 m increments without refitting. Give shifts an equal comparison line and retain ties.

## Measured

Treat a line as strongly supported only if four fifths of points are within 20 m on two or more earlier vintages and alternatives 40 to 500 m away rank at least 90 percent worse by mean distance. Keep annual categories separate from physical water.

## Results

California records supplied 61, 55, 55 and 60 local polygons in the 2020 through 2023 vintages. All 37 ten-metre samples lie near an edge, averaging 1.05 m away. All 94 translated lines at least 40 m away were farther from mapped boundaries on average.

Of the 111 opposing 30 m pairs, 98 have a distinct identified field on each side. Both sides were rice in 2020 and 2023. The south side was unclassified in 2021 and the north in 2022.

## Physics

The physical division can persist while crop designations change. Coarse flooded elevations cannot justify putting opposing fields in the same storage unit.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Carry separate candidate land units into the offline comparison. Area alignment alone does not establish their outlets.

## Limitations

The service revisions may postdate the target and may themselves use optical imagery. A matching crop edge supports agricultural layout, not pumping or the presence of an impermeable barrier.

The four maps share boundary geometry. They are repeated evidence of field layout, not four independent measurements of elevation or water level.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:34:51.717151+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-land-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-land-20261230.json)
