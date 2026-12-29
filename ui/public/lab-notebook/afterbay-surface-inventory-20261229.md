# Which thermal satellite images show the Afterbay during the forecast seasons?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-inventory-20261229.html) · Afterbay thermal satellite check · 2026-12-29 · completed

Fifteen public thermal scenes cover the study box before local water quality screening.

## Question

Can small public thermal scenes identify actual surface conditions near the reservoir release?

## Method

Query the Microsoft Planetary Computer Landsat Collection 2 Level 2 catalog for May 15 through July 28 in each of five eligible years. Retain Tier 1 daytime Level 2 science products from Landsat 8 or 9 covering the study box. For each of three 25-day windows select the lowest scene cloud cover, breaking ties by proximity to the midpoint and then item ID. Freeze scene choice before surface inspection. Preserve provenance, acquisition and known processing time, cloud, scale and quality references. Stop on service restrictions or any rate limit.

## Measured

Collect no more than 15 small spatial windows and retain no signed access query strings. Preserve partial coverage, source limits and any failures. Do not treat missing images as absence of warm water.

## Results

Among 100 candidate catalog entries, 39 passed the platform, processing and full-footprint checks. All fifteen 25-day periods have a selected image.

A total of 180 byte ranges supplied 17,219,909 bytes of image blocks and headers. Only three local bands per scene were retained. The sensor and processing identifiers remain explicit.

## Physics

An image can cover a site and still leave no usable measurement at that site. Clouds, uncertainty and the amount of resolvable water must be checked independently.

## Prediction

Scene availability does not establish a day-ahead forecast or a complete summer record.

## Decision

Use the frozen selection only. Do not substitute clearer local pixels from other dates after inspection.

## Limitations

Historical skin-temperature survey of Thermalito Afterbay only. Up to 15 small Landsat Level 2 windows over 2021, 2022, 2023, 2024 and 2026. No 2025, credentials, paid access, USGS API or operating changes. The U.S. Geological Survey supplies public Landsat data through the Microsoft Planetary Computer. Preserve stable unsigned identifiers only. Use earlier DWR thermometer and release archives. Local geometry, bathymetry, channel depth and release temperatures remain distinct questions.

Warm-season daytime overpasses. The site is an approximate point below the dam. Water classifications, thermometer location and the heat carried by the release are separate uncertainties. No operational change.

## Reproduction

Verify the study with python -B verify_final.py public. Use the archived inputs and exact offline replay instructions in reproduce.md for the numerical comparison.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-inventory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-surface-inventory-20261229.json)
