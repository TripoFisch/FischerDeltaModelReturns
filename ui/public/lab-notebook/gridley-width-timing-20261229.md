# What other evidence is needed before correcting an apparent station jump?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-timing-20261229.html) · Gridley shoreline and gauge context · 2026-12-29 · completed

The June 17 satellite pass came after the last disputed daily heat interval. The overpass cannot explain the timing of a full-day exposure.

## Question

Could remote agreement, rating drift or tributary changes explain a disagreement without an instrument fault?

## Method

Compare the position of each scene in the 2026 outage history. Carry release, temperature-screen dates and 15-minute stage comparisons as independent context fields. Keep station-derived discharge and stage in one evidence family. Explicitly distinguish coincident open-water shifts from uncertainty during unmatched temperature days.

## Measured

Do not infer sensor accuracy, fish condition or a corrected ecological threshold. Require an actual independent level record for a gauge conclusion.

## Results

June 12, 17 and 22 overpasses were near 19:04 UTC, each about four minutes from the nearest water-level reading. On those hours discharge estimates ranged from 163.70 to 198.47 m³/s.

The earlier temperature screen used days ending at 08 UTC, including June 17. The 19 UTC overpass came about eleven hours after the final interval ended.

## Physics

A local level, its computed flow, an upstream release and one daylight image describe different aspects of a changing river.

## Prediction

No overpass independently verifies a warm and high-flow daily average or fish behavior.

## Decision

Keep the disputed dates in the measured screen and retain all timestamp and source distinctions.

## Limitations

Imaging diagnosis only, without changing any reported level or model. Hold a fixed corridor from the two earlier 2022 Gridley crops. Select up to eight 2024 and ten 2026 optical dates using only scene identifiers, coverage, dates and cloud metadata before comparing levels. Use 1600 m squares with green, near-infrared and scene classification from public Copernicus Sentinel-2 imagery. No 2025. Keep actual scenes and raw California data private with hashes. Retain unsupported scenes, gaps and coverage limits.

The satellite comparison observes open-water extent at particular overpasses. Stage and computed discharge are dependent, and neither air imagery nor a later release independently measures water depth or the station datum.

## Reproduction

Run python -B verify_final.py public for the public evidence check. Follow reproduce.md for an offline rerun using the archived optical subsets, CDEC responses and 2022 reference crops.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-timing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-width-timing-20261229.json)
