# Does one family of roughness formulas work when all of the steep observations come from outside training?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-transfer-split-20261229.html) · Steep streams · 2026-12-29 · completed

Combining two roughness descriptions helped on one external subset and lost on the other.

## Question

The 24 rows with a recoverable width represent another geometry and a different slope. One reference calibration at that site is unavailable. Can roughness heterogeneity improve on a single formula?

## Method

On previously examined data compare velocity from the centerline and the entire bed laws using equal partition and the registered hard and smooth classifications. Stay with actual archived slope and R. Use the first 11 Tsinghua calibration groups only for the fitted bed law. Assign a near-uniform section the bed law, a transverse departure the centerline law, and compare the reverse arrangement too. Retain the 24 and 59 rows separately. No new fits. Do not count the 167 derived slopes as independent.

## Measured

Keep all comparisons descriptive because the data have already informed the proposed rule. Require lower squared and absolute relative error than each component on both direct slope sets. Report failed cases.

## Results

On 24 steep records the smooth choice gave velocity error 0.111 m/s against 0.120 for whole-bed and 0.129 for centerline relief.

On 59 other direct-slope records the smooth choice gave 0.129 m/s, worse than the centerline estimate at 0.116. Reversing the weights gave 0.212.

## Physics

A centerline can be representative for one section and misleading in another. The anonymous records do not resolve that distinction in advance.

## Prediction

The mixed method did not beat both components on the two available subsets.

## Decision

Reject a general mixed rule. Require independent survey context.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-transfer-split-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-transfer-split-20261229.json)
