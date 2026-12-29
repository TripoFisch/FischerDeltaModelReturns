# How often would using reported survey offsets move a section to a different path?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-offsets-20261229.html) · Field survey mapping · 2026-12-29 · completed

Applying the reported along-stream distance can leave the model or cross an intervening branch.

## Question

Earlier measurements moved by up to 79 km from a fixed station location. How many signed offsets actually map within the modeled river, within these imagery cutouts, close to other gauges or across any registered junction?

## Method

Preserve the signed along-stream distance with original units. Starting at the registered station, move only along an available model axis, never on a presumed bearing. Keep unsupported directions, off-axis gauges, offsets beyond the model extent and out-of-frame locations separately. Report alignment and branch crossings by year. Do not snap a missing channel to the nearest wet pixel. Use axis distances only as hypothetical survey locations.

## Measured

Keep every location in the results. Require consistency in two dated images and sensitivity to independent thresholds before treating a visible feature as persistent. Retain every unresolved date, crossing and field offset. No geometry adjustment on aerial evidence alone. Require a separately confirmed flow path and independent hydrometric test before a model decision.

## Results

At downstream Newman 24 reported offsets cross the registered tributary distance, 16 cross the routed Merced inlet and four pass the upstream release reference. The corresponding hypothetical projected-start counts are ten, four and three.

At Wheatland ten of 72 rows would lie upstream of the model and ten more require extrapolation. Clear and Cottonwood have 192 signed offsets with no local modeled axis.

## Physics

A component survey need not follow the primary centerline. The counts diagnose alignment risk, without identifying where a crew actually crossed.

## Prediction

No surface pixels were used to select new locations or remove observations.

## Decision

Keep unsupported positions explicit and verify alternate branches before using surveyed shape as local truth.

## Limitations

Sturgeon 2.1.3 internal work at locations implicated in the earlier survey-identity study. Use only public, bounded 2020 and 2022 aerial subsets and the 2017–24 field measures already studied. No reserved dates or 2025 data. No forecast gains or changes to production. An aerial photograph cannot reveal the bed, velocity, flow sign, a crossing beneath a bridge, or a flood pathway's connectivity at another stage. Treat visible water and survey offsets as independent diagnostic evidence. No source imagery in the public repository.

The numerical tests are isolated research only. No production change. These are historical measurements of spatial agreement. Public imagery statistics are derived from USDA NAIP via the California Department of Fish and Wildlife under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the 2020 and 2022 USDA NAIP subsets. Follow the offline instructions, then run python -B verify_flights.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-offsets-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-aerial-offsets-20261229.json)
