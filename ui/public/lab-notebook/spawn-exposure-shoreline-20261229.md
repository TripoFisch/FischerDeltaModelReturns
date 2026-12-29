# Do the Feather station coordinates fall on the water that each sensor reports?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-shoreline-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

A divided reach sits close to the Thermalito outlet. Several nominal station coordinates are poor channel-center markers.

## Question

A total release point need not be a physical thermometer. A coordinate near an outlet could be on land or on a different branch. Can imagery confirm how FRA, THA, FTA, FOW and Gridley should be treated?

## Method

Collect a bounded 2022 NAIP aerial view of the Thermalito outlet and small Sentinel-2 Level 2A windows from two dates in the May–July 2022 fit period. Select the least cloudy scene covering all five positions in each half, with time and identifier breaking ties. Inspect nearest classified water for green versus near-infrared contrast greater than zero, sensitivity at ±0.10, and the scene water class. Report distances and neighborhood support with ambiguous banks and shadows explicit. If coverage is inadequate retain the metadata interpretation without forcing a connection.

## Measured

Use static geometry evidence only. No forecast score, biological inference or hydraulic correction from an image. Preserve source links, georeferencing and checksums with derived summaries. Keep all raw images and band extracts in the separate acquisition cache.

## Results

The 2022 aerial image shows a side outlet near a bend with a split around a bar. The Sentinel water class lay approximately 73 and 13 m from FTA in May and July, while THA was roughly 445 and 250 m away.

The first normalized reflectance pass often returned distances hundreds of metres greater than the scene class. At FRA both dates placed classified water nearly 100 m from the coordinate.

## Physics

Image size, nominal coordinates and partially obscured channels all matter. Nothing here identifies the position of a submerged sensor or its lateral mixing fraction.

## Prediction

Geography motivates a downstream contrast test only. The conflicting signal required a scale audit.

## Decision

Keep the geometry unchanged and test both possible signs of incomplete mixing.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-shoreline-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-shoreline-20261229.json)
