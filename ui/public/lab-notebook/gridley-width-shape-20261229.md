# Which nearby pixels actually describe the Feather River?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-shape-20261229.html) · Gridley shoreline and gauge context · 2026-12-29 · completed

The mapped river bends southeast of the gauge and widens into an adjoining water patch. That patch needs a separate sensitivity test.

## Question

Can an earlier shoreline distinguish the active river from floodplain ponds or irrigated land near the gauge?

## Method

Use only the independent 2022 crops. Join small gaps in a water agreement mask, locate the nearest connected river to the CDEC position and freeze a 60 m bank buffer with 30 and 90 m alternatives. Retain only the central 700 m radius. Describe connected length, bends, water areas and the displacement of the catalogued instrument. Inspect the mask geometry directly without moving the site.

## Measured

Require a connected river spanning at least one kilometre with visible water on either side of the nominal gauge, plus actual station and corridor geometry evidence. Reject inferred bed elevation or correction from satellite position.

## Results

The 2022 control mask spanned 1,180 m north to south and 810 m east to west inside a 700 m radius. The nearest qualifying water pixel center lay 23 m from the station coordinate.

The reference contained 139,400 m² of apparent water. The 60 m buffer defined 3,291 analysis cells. The unshifted footprint was frozen before the new overpasses were selected.

## Physics

The outline supports testing a bank change. Closing small gaps to locate the channel cannot establish whether the downstream patch is connected.

## Prediction

This is a spatial diagnosis with no measured depth or flow direction from the satellite.

## Decision

Keep the separate stem and lobe comparisons. Do not move the gauge or alter the modeled river.

## Limitations

Imaging diagnosis only, without changing any reported level or model. Hold a fixed corridor from the two earlier 2022 Gridley crops. Select up to eight 2024 and ten 2026 optical dates using only scene identifiers, coverage, dates and cloud metadata before comparing levels. Use 1600 m squares with green, near-infrared and scene classification from public Copernicus Sentinel-2 imagery. No 2025. Keep actual scenes and raw California data private with hashes. Retain unsupported scenes, gaps and coverage limits.

The satellite comparison observes open-water extent at particular overpasses. Stage and computed discharge are dependent, and neither air imagery nor a later release independently measures water depth or the station datum.

## Reproduction

Run python -B verify_final.py public for the public evidence check. Follow reproduce.md for an offline rerun using the archived optical subsets, CDEC responses and 2022 reference crops.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-shape-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-width-shape-20261229.json)
