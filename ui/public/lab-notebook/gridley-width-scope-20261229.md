# Can Sentinel-2 observe this Gridley reach at useful times?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-scope-20261229.html) · Gridley shoreline and gauge context · 2026-12-29 · completed

All 18 optical dates were retrieved within the small-area download limit. One essential reference scene was obscured.

## Question

Which usable scenes bracket the June 2026 reporting anomaly without selecting dates for desired results?

## Method

Use public Earth Search Level 2A scenes covering the Gridley square on tile 10SFJ. Select the lowest scene cloud fraction per nine-day bin, eight May 19–July 30 bins in 2024. In 2026 use two May 19–June 1 controls, three June 11–23 disputed dates, five June 25–July 30 controls from equal-length bins. Deduplicate overpasses, prefer full coverage and preserve absences. Enforce a 300 MB transfer limit and stop on rate limits.

## Measured

Require exact acquisition timestamps, source URLs, full window support and pinned checksums before comparing. Keep cloudy and missed dates explicitly.

## Results

There were 14 candidate 2024 and 17 candidate 2026 overpasses. The date and cloud rule chose eight calibration, two earlier, three disputed and five later scenes.

The catalogues, metadata and selected raster blocks totaled 118,040,940 bytes. Each retained crop covers 1.6 km by 1.6 km. The June 27 scene was only 17.9% usable over the river corridor.

## Physics

Small cloud-free-looking footprints can still miss the river. Coverage must be checked at the actual location.

## Prediction

Overpasses are instantaneous historical observations. They do not measure forecast skill.

## Decision

Keep all selected dates and the unsuccessful comparison. Avoid using an image as a water-level benchmark without local support.

## Limitations

Imaging diagnosis only, without changing any reported level or model. Hold a fixed corridor from the two earlier 2022 Gridley crops. Select up to eight 2024 and ten 2026 optical dates using only scene identifiers, coverage, dates and cloud metadata before comparing levels. Use 1600 m squares with green, near-infrared and scene classification from public Copernicus Sentinel-2 imagery. No 2025. Keep actual scenes and raw California data private with hashes. Retain unsupported scenes, gaps and coverage limits.

The satellite comparison observes open-water extent at particular overpasses. Stage and computed discharge are dependent, and neither air imagery nor a later release independently measures water depth or the station datum.

## Reproduction

Run python -B verify_final.py public for the public evidence check. Follow reproduce.md for an offline rerun using the archived optical subsets, CDEC responses and 2022 reference crops.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-scope-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-width-scope-20261229.json)
