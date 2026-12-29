# Could a single depth plus cross-stream topography distinguish obstruction from distributed drag?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-transects-20261229.html) · Steep streams · 2026-12-29 · completed

The difference between a line and a full-bed survey helped diagnose flow, but the rule was fragile.

## Question

The archive does not identify obstacle types. In the development data the middle block has centerline and whole-bed relief agreeing to a few percent, whereas the last block often has much less centerline variation. Do these geometric signatures distinguish water pushed over a sill from water moving around local obstacles?

## Method

Use the one reference row only. If absolute centerline-to-bed spread difference divided by bed spread is within 5%, test a critical control. If centerline spread falls below 80% of bed spread, test a shallow exponent. Otherwise preserve Manning. Separately try a smooth blend with Gaussian scale 5% around unity and a shallow-flow ramp from 0.9 to 0.7 in the remaining weight. Include the hydrostatic simplification, half and double tolerance, the early 11 setups and all original held blocks. This is an exploratory test after seeing the development distributions, not independent validation. Do not infer which exact obstacle was present.

## Measured

Require lower depth RMSE and absolute bias in all blocks both directions, distinguish success from an after-the-fact fit, and test 2% and 10% relative changes in line variation. No use of future targets or subsequent roughness at another flow. A result cannot be exported to a Bay cell without two relevant surveys.

## Results

The smooth geometry blend gave 5.11 mm against 12.04 for Manning on the higher-flow test. In the reverse direction it gave 4.03 against 7.19.

The first block worsened from 3.50 to 6.18 mm going up. A 10% increase to the line measure changed the hard rule from 5.53 to 10.95 mm overall.

## Physics

The lateral arrangement of obstacles matters. Choosing a regime from a small difference between two survey measures is fragile.

## Prediction

These exploratory results follow inspection of the same geometry and cannot support a transfer claim.

## Decision

Retain a research hypothesis about mapped structure, not the fitted switching rule.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-transects-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-transects-20261229.json)
