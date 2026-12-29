# Can mapped local differences in width improve future section shape at known discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-physics-20261229.html) · River line and bank geometry · 2026-12-29 · completed

A closer channel line does not fix the measured hydraulic width at Wheatland.

## Question

A narrowed low-flow channel might explain some variation between survey offsets, but actual future survey positions are unknown. Do spatial width ratios derived from 2020 alone improve the broad geometry comparison?

## Method

Fit prior single-channel 2017–22 records using the gauge's measured discharge as a control. Learn a local tendency from the 2020 normal width relative to the station's earlier section-width mixture. Use only past offset probabilities conditioned on discharge to estimate likely future section width shifts. Compare full proportional area response, unchanged area with depth compensation and a partial adjustment. Keep a diagnostic with the actual later offset ineligible. Assess all matched 2023 and 2024 stations with fallback unchanged outside support, plus the subset where legal estimates differ. Record whether changes represent a physical section or a sampling mixture.

## Measured

Require lower station-balanced root mean squared logarithmic error and typical percentage error for width, area and depth in both later years, no station more than 5% worse, and a paired improvement interval excluding zero. If few stations qualify, retain the physical mechanism for research only. No claim of forecast skill from conditioning on future survey flow.

## Results

Only downstream Newman and Yuba qualify at the original reference. Wheatland qualifies after projecting the origin. Width log error there rises from 0.3549 to 0.3901 in 2023 and 0.6405 to 0.6686 in 2024.

The projected wide-channel adjustment raises area log errors from 0.3030 to 0.3054 across 26 stations and from 0.3651 to 0.3658 across 30. Fixed area improves depth only in the first year. The later-location diagnostic also fails.

## Physics

Aerial width tendencies can reflect how crews select a section. They do not determine bathymetry or a consistent hydraulic radius.

## Prediction

All three area responses fail the broad geometry gate and only three stations can activate the projected estimates.

## Decision

Reject the width-based adjustments. Keep the geometric result separate from hydraulic forecasting.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-physics-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-physics-20261229.json)
