# Could a surface gradient have informed the missed warm weeks at forecast time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-warning-20261229.html) · Afterbay thermal satellite check · 2026-12-29 · completed

No historical launch met the combined imaging and publication requirements.

## Question

Were usable satellite products actually published before forecast starts and close enough in time to describe incoming water?

## Method

Check imaging, processing and catalog times separately against the original 39 starts each in 2023, 2024 and 2026. Only where artifact availability is evidenced compare the latest valid past scene, at most seven days old, to holding the latest daily mean FTA at day one and mean week two. Compare raw skin, offset relative to contemporaneous FTA and recent northern contrast as restricted diagnostics. Keep unavailable launches explicit.

## Measured

No issued claim from catalog creation or an observation timestamp alone. Require at least five different previously available images per comparison year for a forecast test. Otherwise publish only timing support and diagnostics. No substitution of hindsight data.

## Results

Of 117 starts across three seasons, eight had a usable overpass in the preceding seven days. None had a qualifying processed, catalogued and archived product.

The image acquired June 15, 2026 was processed June 17 and catalogued June 25. There were at most three images per year, below the five-scene minimum for forecasting.

## Physics

A passing satellite and a processed water-temperature product are separated by real time. The observed gradient cannot be given to earlier launches.

## Prediction

There is no eligible comparison to holding the last reading, either on day one or in week two.

## Decision

Keep the scene as a diagnostic only. No improvement in advance warning is claimed.

## Limitations

Historical skin-temperature survey of Thermalito Afterbay only. Up to 15 small Landsat Level 2 windows over 2021, 2022, 2023, 2024 and 2026. No 2025, credentials, paid access, USGS API or operating changes. The U.S. Geological Survey supplies public Landsat data through the Microsoft Planetary Computer. Preserve stable unsigned identifiers only. Use earlier DWR thermometer and release archives. Local geometry, bathymetry, channel depth and release temperatures remain distinct questions.

Warm-season daytime overpasses. The site is an approximate point below the dam. Water classifications, thermometer location and the heat carried by the release are separate uncertainties. No operational change.

## Reproduction

Verify the study with python -B verify_final.py public. Use the archived inputs and exact offline replay instructions in reproduce.md for the numerical comparison.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-warning-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-surface-warning-20261229.json)
