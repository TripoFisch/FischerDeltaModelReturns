# What obscured the most useful matching image?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-cloud-20261229.html) · Gridley shoreline and gauge context · 2026-12-29 · completed

Clouds covered most of the river on the one reference date with nearly identical upstream supply.

## Question

Was the June 27 overpass physically similar to June 22 but optically unusable?

## Method

Separate whole-scene cloud metadata from the local scene classification in the exact river corridor. Report cloud and cirrus, unclassified cells, number of valid samples, the pre-existing level and release comparisons and the portion of the river missing. Include an overlap-only count and bounds for the omitted cells without scoring or inventing a river level.

## Measured

Keep the existing 90% support gate. No interpolation, inpainting or using cloud-affected values as measured open water.

## Results

On June 22 and 27 the three-hour delayed releases were 142.24 and 141.58 m³/s. The nominal stage fell from 23.11 to 22.79 m.

Whole-scene cloud cover on June 27 was 34.42%. Within the river mask 2,702 of 3,291 cells were cloud or cirrus. Only 589 could be compared. Treating all missing cells as dry or wet spans 0 to 270,200 m².

## Physics

A scene-wide cloud percentage cannot certify a small channel. The remaining pixels also missed visible water in the original contrast check.

## Prediction

At 17.9% support the nearest image pair failed the 90% requirement.

## Decision

Do not interpolate a shoreline or water level through this cloud. Keep the unresolved comparison visible.

## Limitations

Imaging diagnosis only, without changing any reported level or model. Hold a fixed corridor from the two earlier 2022 Gridley crops. Select up to eight 2024 and ten 2026 optical dates using only scene identifiers, coverage, dates and cloud metadata before comparing levels. Use 1600 m squares with green, near-infrared and scene classification from public Copernicus Sentinel-2 imagery. No 2025. Keep actual scenes and raw California data private with hashes. Retain unsupported scenes, gaps and coverage limits.

The satellite comparison observes open-water extent at particular overpasses. Stage and computed discharge are dependent, and neither air imagery nor a later release independently measures water depth or the station datum.

## Reproduction

Run python -B verify_final.py public for the public evidence check. Follow reproduce.md for an offline rerun using the archived optical subsets, CDEC responses and 2022 reference crops.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-cloud-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-width-cloud-20261229.json)
