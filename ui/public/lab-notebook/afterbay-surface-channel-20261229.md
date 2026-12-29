# How does surface temperature differ from the water entering the downstream branch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-channel-20261229.html) · Afterbay thermal satellite check · 2026-12-29 · completed

The southern surface exceeded the downstream river thermometer by a median 8.26°C.

## Question

Can an archived river thermometer and releases constrain the relationship between skin temperature and discharge temperature?

## Method

For each valid overpass compare the southern water and broad reservoir median to near-time FTA below the release and FRA above the junction. For 2023, 2024 and 2026, where discharge records exist, compare conditional release temperatures from a mass balance. Distinguish this proxy from the outlet gauge, check release share and volume closure, reject unresolved shares, and compare fixed standard time with an alternate summer clock. Retain direct readings and the ±0.3°C proxy sensitivity.

## Measured

Require valid scene timing, water and cloud checks, adequate separation from land, comparable support in multiple summers and explicit sensitivity to sample position, quality screens and time offsets. No outlet temperature, thermal warning or forecast change can follow from skin temperatures alone.

## Results

On the four comparable dates with discharge, the southern surface exceeded a conditional release estimate by 5.47–9.85°C. The alternative summer clock gives 4.99–9.42°C.

On June 15, 2026, the conditional release estimate was 20.08°C and FTA recorded 19.56°C. The surface median of 27.76°C was higher by 7.68°C than the estimate. Even the combined thermometer and retrieval stress leaves a gap of 5.67°C on that date.

## Physics

The discharge estimate assumes instantaneous complete mixing. A measured river temperature and surface radiance can describe very different water.

## Prediction

The observations do not validate direct use of the surface in a release forecast.

## Decision

Reject surface substitution. Seek direct water-column and release measurements.

## Limitations

Historical skin-temperature survey of Thermalito Afterbay only. Up to 15 small Landsat Level 2 windows over 2021, 2022, 2023, 2024 and 2026. No 2025, credentials, paid access, USGS API or operating changes. The U.S. Geological Survey supplies public Landsat data through the Microsoft Planetary Computer. Preserve stable unsigned identifiers only. Use earlier DWR thermometer and release archives. Local geometry, bathymetry, channel depth and release temperatures remain distinct questions.

Warm-season daytime overpasses. The site is an approximate point below the dam. Water classifications, thermometer location and the heat carried by the release are separate uncertainties. No operational change.

## Reproduction

Verify the study with python -B verify_final.py public. Use the archived inputs and exact offline replay instructions in reproduce.md for the numerical comparison.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-channel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-surface-channel-20261229.json)
