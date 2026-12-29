# Are the depth and velocity results stable under measurement and section assumptions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-stress-20261229.html) · Steep streams · 2026-12-29 · completed

The physical section assumption mattered more than a small change to the laboratory slope.

## Question

Which differences could follow from measurement resolution, water slope, finite sidewalls or the definition of mean depth?

## Method

Keep original measurements, perturb reported slope by 10% and mean depth by 2 mm up and down separately, and where available compare the rectangular hydraulic radius with wide-channel depth. Repeat the measured grouping with each withheld family omitted. Report direction reversals, empirical and artifact-sensitive wins, no unreported calibration or changes to test support.

## Measured

Require smaller velocity RMSE and relative absolute error than Sturgeon's fixed roughness on matched observations, no family worsening by more than 5%, no difference in support, finite positive results and robust sign under slope and depth perturbation. Keep each matched subset separate. Formulae developed from these same measurements establish only retrospective fit. Measured roughness must be independent of the target. No claim of improved Bay predictions.

## Results

With a 10% slope decrease or increase the fitted bed law gave 12.02 or 12.07 mm against 13.21 or 15.22 mm for calibrated Manning.

Dropping finite sidewall effects increased the fitted bed error to 14.54 mm, above the 14.10 mm control. The first and third blocks still had adverse cases.

## Physics

Using hydraulic radius or full depth affects drag, especially when width is modest relative to depth.

## Prediction

The pooled improvement survived small slope changes. It did not survive the wide-channel simplification.

## Decision

Keep geometry sensitivity visible. Reject an assumption that all sections are effectively wide.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-stress-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-stress-20261229.json)
