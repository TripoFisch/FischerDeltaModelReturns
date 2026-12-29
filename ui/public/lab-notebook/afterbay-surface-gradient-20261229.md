# Is the southern release end systematically warmer than the northern reservoir?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-gradient-20261229.html) · Afterbay thermal satellite check · 2026-12-29 · completed

The area near the release was warmer on all six usable dates, with a median gap of 2.96°C.

## Question

Earlier reports describe unequal temperatures in different sections of the Afterbay. Do more recent surface readings show the same pattern?

## Method

Within eligible interior water compare the southern 0.5–2 km from the archived outlet gauge, a middle belt at 2–5 km and water farther than 5 km northward. Compare per-scene medians and the direction of change across years. Test block medians, quality uncertainty limits, alternative shore buffers, release reference offsets and a stricter cloud check. Retain the north and south separately if disconnected at a crossing. Do not select a pixel based on agreement with river thermometers.

## Measured

Require valid scene timing, water and cloud checks, adequate separation from land, comparable support in multiple summers and explicit sensitivity to sample position, quality screens and time offsets. No outlet temperature, thermal warning or forecast change can follow from skin temperatures alone.

## Results

The individual southern excesses span 0.35–4.81°C. Weighting qualifying 300 m squares equally gives a median of 2.76°C.

On June 15, 2026, the broad southern and distant surface medians were 27.76°C and 22.95°C. The three planned 2024 dates did not resolve both sectors at the primary uncertainty threshold.

## Physics

Different renewal times and heat gains could separate inlet and release-side surfaces. Temperature can also differ between the skin and the water below it.

## Prediction

The spatial pattern motivates testing a separate heat store. It cannot supply a measured discharge temperature.

## Decision

Test distinct reservoir pathways in a separate forecast study. Do not set an operating offset.

## Limitations

Historical skin-temperature survey of Thermalito Afterbay only. Up to 15 small Landsat Level 2 windows over 2021, 2022, 2023, 2024 and 2026. No 2025, credentials, paid access, USGS API or operating changes. The U.S. Geological Survey supplies public Landsat data through the Microsoft Planetary Computer. Preserve stable unsigned identifiers only. Use earlier DWR thermometer and release archives. Local geometry, bathymetry, channel depth and release temperatures remain distinct questions.

Warm-season daytime overpasses. The site is an approximate point below the dam. Water classifications, thermometer location and the heat carried by the release are separate uncertainties. No operational change.

## Reproduction

Verify the study with python -B verify_final.py public. Use the archived inputs and exact offline replay instructions in reproduce.md for the numerical comparison.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-gradient-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-surface-gradient-20261229.json)
