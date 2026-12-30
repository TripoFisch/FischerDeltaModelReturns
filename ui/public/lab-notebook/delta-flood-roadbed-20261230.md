# Does a one-metre terrain transect capture the flood crossing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-roadbed-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A flat mapped surface spread small discharges across more than a kilometre. A hypothetical narrow channel recovered low widths, but shifting it by 100 m worked just as well.

## Question

Can the area and observed wet width at Woodland distinguish a broad terrain transect from an inferred channel below the flat surface?

## Method

At each known downstream survey offset cut transverse profiles through the existing 3DEP raster relative to the station point. Invert the observed wet area to determine geometric wet width, then challenge it with a narrower submerged incised channel and offset, angle and central-profile controls.

## Measured

Report widths at fixed measured areas, terrain ties, angular sensitivity, explicit location exclusions and error on the ten earlier observations independently of the later surveys.

## Results

The nominal one-metre transects contained 1,393 to 1,407 samples at the same 3.89 m elevation. All ten raw cuts reached a profile edge. Removing a narrow strip to represent a submerged channel lowered mean absolute width error from 763.5 to 100.8 m at the supplied measured areas.

The four low flows improved from 1,347 to 7.5 m. Shifting the channel 100 m in either direction gave the same low-flow error. At the two intermediate discharges error fell from 887.5 to 228.7 m. At the four higher flows it rose from 117.9 to 130.1 m.

At the three reported downstream positions, nominal width error fell from 966.6 to 92.9 m. Five altered profiles still reached the sampled edge. Varying the crossing angle by 10 degrees gave overall errors of 105.8 and 136.2 m.

## Physics

A terrain product that replaces submerged beds with a horizontal water surface cannot resolve how a narrow channel fills before the floodway opens. The missing capacity matters. These tests cannot identify the actual channel position.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Retain the evidence for missing submerged geometry. Do not carve this hypothetical channel into Woodland or New Hope. Seek surveyed sections or independently mapped underwater terrain.

## Limitations

This experiment supplies the measured wetted area and tests width only. A 62.79 m width and 3.99 m effective depth from a different season define an idealized cut. It is not a bathymetric measurement.

Seven surveys lack an offset. The profiles assume an approximately transverse crossing. Wet profile edges signal truncation. Ground survey and field visits span different years. Gauge and terrain datums are not linked.

## Reproduction

Use the offline steps in tools/validation/delta_flood_sections_20261230/README.md. The replay requires the previously checked Woodland source responses and one-metre terrain cache. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after reading the previous DEM receipt and observation support. No new terrain profiles were sampled.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-roadbed-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-roadbed-20261230.json)
