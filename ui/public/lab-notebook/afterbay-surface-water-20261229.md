# Does the satellite actually resolve the water near the gate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-water-20261229.html) · Afterbay thermal satellite check · 2026-12-29 · completed

The reservoir is identifiable, but the narrow outlet is not a suitable thermal observation site.

## Question

Can reservoir pixels near the old release thermometer be isolated from land, the receiving Feather and off-channel ponds?

## Method

Use the largest connected water area intersecting the interior box. Mask image fill, cloud, dilated cloud, cirrus, shadows and snow using the official bit flags. Exclude invalid thermal values. Compare a strict four-pixel interior with two- and six-pixel guards at 30 m and fixed distance bands from the approximate historical outlet position. Keep distinct water components and report unsupported samples, extent, nominal thermal resolution and station offsets. Count wide-water neighborhoods rather than assigning every pixel independent weight.

## Measured

Require valid scene timing, water and cloud checks, adequate separation from land, comparable support in multiple summers and explicit sensitivity to sample position, quality screens and time offsets. No outlet temperature, thermal warning or forecast change can follow from skin temperatures alone.

## Results

The largest persistent-water component covers 11.29 km². Both independent reservoir reference points lie within 21 m of its retained centers. The closest retained group center is about 353 m from the historical channel location.

Six of the 15 selected dates support the primary comparison at both ends. Eligible southern water covered 25 qualifying 300 m squares per scene. Other large water groups were kept separate.

## Physics

The roof of a bridge or narrow channel can disrupt a water mask. A connected surface footprint does not measure hydraulic exchange or withdrawal depth.

## Prediction

The thermal imagery cannot directly initialize temperatures at the historical release site.

## Decision

Keep the broad reservoir mask as a diagnostic and retain the unresolved channel location.

## Limitations

Historical skin-temperature survey of Thermalito Afterbay only. Up to 15 small Landsat Level 2 windows over 2021, 2022, 2023, 2024 and 2026. No 2025, credentials, paid access, USGS API or operating changes. The U.S. Geological Survey supplies public Landsat data through the Microsoft Planetary Computer. Preserve stable unsigned identifiers only. Use earlier DWR thermometer and release archives. Local geometry, bathymetry, channel depth and release temperatures remain distinct questions.

Warm-season daytime overpasses. The site is an approximate point below the dam. Water classifications, thermometer location and the heat carried by the release are separate uncertainties. No operational change.

## Reproduction

Verify the study with python -B verify_final.py public. Use the archived inputs and exact offline replay instructions in reproduce.md for the numerical comparison.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-surface-water-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-surface-water-20261229.json)
