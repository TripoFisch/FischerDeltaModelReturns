# Can a localized flow control explain different sensitivities to discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-crest-20261229.html) · Steep streams · 2026-12-29 · completed

The effective-crest hypothesis explained one block especially well and failed another.

## Question

A raised control would require upstream head even at low discharge. This could flatten the depth response compared with a uniform bed. How much can one depth at a known flow identify?

## Method

Treat all Tsinghua comparisons as development now. At the minimum flow infer nonnegative effective sill height from specific energy relative to a critical control over the full width, using head = depth plus velocity squared over twice gravity. For each higher flow solve the subcritical upstream energy branch by bisection. Reverse the reference direction separately. Contrast a critical-flow solution, a direct hydrostatic offset on critical depth and a partial branch using a half-weight with the original Manning prediction. Report unsolved or physically inadmissible cases. No claim of an actual sill in unlabeled setups.

## Measured

Require smaller matched depth RMSE and absolute bias than the original one-point control in all test blocks and both directions. Require Froude number under one and normalized energy residual below one in a million for the critical solution. Report failures.

## Results

With the lowest reference, the energy solution cut error from 23.06 to 3.07 mm in block B but increased block A from 3.50 to 8.81. Overall it gave 6.45 against 12.04.

The simpler hydrostatic change gave 5.13 mm and a half-weight blend gave 6.00. The held subcritical predictions stayed below Froude number 0.40, with energy residual below 10⁻¹⁵ for the full solution.

## Physics

A flow control can flatten depth response, but an effective head offset is not an observed sill.

## Prediction

Both directions show benefits on some beds and a large loss on the first block.

## Decision

Reject a universal crest interpretation. Seek independent structure maps.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-crest-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-crest-20261229.json)
