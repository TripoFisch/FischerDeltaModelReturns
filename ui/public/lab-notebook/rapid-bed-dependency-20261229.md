# Do several flows over the same bed exaggerate confidence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-dependency-20261229.html) · Steep streams · 2026-12-29 · completed

The average reduction in depth error is not conclusive across beds.

## Question

The held laboratory rows include three or four runs per arrangement. Does a result persist when the independent unit is the bed?

## Method

Using only the 33 withheld configurations, summarize each setup's measured-flow depth error at fixed slope. Generate 5,000 paired resamples of setups drawn uniformly with replacement at NumPy seed 292026. Report observed paired wins and empirical 2.5 and 97.5 percentile changes in root mean square depth error relative to both fixed and fitted Sturgeon Manning controls, along with any meaningful losses. Retain comparisons by each of the three held arrangement blocks and repeat after omitting each block.

## Measured

The paired uncertainty limits on reduction must exclude zero and the direction must persist across all blocks. The spread describes these arrangements alone and assumes setup independence. It does not bound field uncertainty.

## Results

The fitted full-bed law won 18 of 33 bed comparisons against calibrated Manning. The observed root mean square reduction was 2.29 mm.

Resampling complete setups gave a central 95% range of −2.01 to +6.21 mm. Block B improved 12.86 mm while block A lost 5.84 mm.

## Physics

Repeated flows on a common bed share geometry. Their errors should not be treated as independent evidence.

## Prediction

The grouped uncertainty includes no improvement and a meaningful loss.

## Decision

Reject a general superiority claim. Keep block-level results and grouped uncertainty.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-dependency-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-dependency-20261229.json)
