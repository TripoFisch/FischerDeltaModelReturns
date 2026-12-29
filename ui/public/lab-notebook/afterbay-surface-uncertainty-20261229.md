# Could a sensor or shoreline error dominate the apparent thermal gradient?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-uncertainty-20261229.html) · Afterbay thermal satellite check · 2026-12-29 · completed

The direction is more consistent than the size of the observed temperature difference.

## Question

Can the observed spatial contrast be explained by uncertain temperature retrieval or proximity to banks?

## Method

Use the Landsat temperature uncertainty band and limits of 1, 2 and 3 K, boundary sensitivity and whole-date omissions. Compare upper and lower median shifts using reported per-pixel uncertainty as a stress rather than independent errors. Report the number of scenes, spatial areas and years. Never interpret repeated 30 m pixels as independent thermal measurements.

## Measured

Require valid scene timing, water and cloud checks, adequate separation from land, comparable support in multiple summers and explicit sensitivity to sample position, quality screens and time offsets. No outlet temperature, thermal warning or forecast change can follow from skin temperatures alone.

## Results

Removing one date at a time gives median excesses of 2.81–3.11°C. Changing the shore buffer to 60 m and 180 m gives 2.77°C and 3.00°C. Grouping solely by distance northward gives 0.76°C.

Only two dates retain the sign under opposite errors at the two ends using reported uncertainty. A 1 K quality limit leaves no supported pair. A 3 K limit yields ten positive differences in ten comparisons.

## Physics

Changing the spatial definition includes different parts of a complex reservoir. Adjacent thermal pixels do not provide independent uncertainty estimates.

## Prediction

A universal reservoir correction or a precise estimate of the vertical heat profile would exceed the evidence.

## Decision

Keep all uncertainty cases and withhold a fixed operational correction.

## Limitations

Historical skin-temperature survey of Thermalito Afterbay only. Up to 15 small Landsat Level 2 windows over 2021, 2022, 2023, 2024 and 2026. No 2025, credentials, paid access, USGS API or operating changes. The U.S. Geological Survey supplies public Landsat data through the Microsoft Planetary Computer. Preserve stable unsigned identifiers only. Use earlier DWR thermometer and release archives. Local geometry, bathymetry, channel depth and release temperatures remain distinct questions.

Warm-season daytime overpasses. The site is an approximate point below the dam. Water classifications, thermometer location and the heat carried by the release are separate uncertainties. No operational change.

## Reproduction

Verify the study with python -B verify_final.py public. Use the archived inputs and exact offline replay instructions in reproduce.md for the numerical comparison.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-surface-uncertainty-20261229.json)
