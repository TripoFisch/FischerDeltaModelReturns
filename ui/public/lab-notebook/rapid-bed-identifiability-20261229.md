# Could two visually different beds produce the same resistance signature at one flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-identifiability-20261229.html) · Steep streams · 2026-12-29 · completed

The second reading did not consistently reveal the best one-point mechanism.

## Question

What is the attainable error if a calculation knows which envelope it follows but has only one depth anchor?

## Method

Compute an explicitly retrospective oracle choosing the lower total squared error per whole held setup between the original single-point 0.6, shallow-flow 0.4 and critical-crest predictions. Compare with selecting the same family by the second measurement only and scoring exclusively on remaining targets under each low and high direction. Compare selection loss and setup stability. Never report this oracle as an achievable forecast.

## Measured

A selected family must beat matched ordinary Manning in each block and direction. The post-hoc oracle is only an upper bound on these choices. Keep descriptive evidence separate from prospective estimates.

## Results

Selecting a mechanism using the second reading matched the retrospective winner for 22 of 33 beds in each direction.

At higher flows the selected model gave 4.93 mm against an unattainable 3.88 mm using the targets to choose. At lower flows these were 4.16 and 2.91. Block A still lost.

## Physics

One additional depth can fail to distinguish an obstacle-dominated response from uniform drag.

## Prediction

Even a strong average does not support choosing one closure from two nearby observations.

## Decision

Keep the retrospective oracle separate and reject it as a forecast.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-identifiability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-identifiability-20261229.json)
