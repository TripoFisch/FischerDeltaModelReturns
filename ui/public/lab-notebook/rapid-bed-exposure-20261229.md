# Does uncertainty in obstacle height matter more than assumed slope?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-exposure-20261229.html) · Steep streams · 2026-12-29 · completed

A single surveyed line could reverse the apparent benefit of detailed bed information.

## Question

If these hydraulic laws require detailed topography, how reliably would they work with a coarser bed survey?

## Method

With fixed calibrations and fixed bed grade, change the measured D84 and three-dimensional elevation spread by plus or minus 15% independently. Also compare using centerline roughness in place of full-bed roughness for the same law. Keep reported ranges and exact feedback losses across all three withheld blocks. Treat perturbations as scenarios. Neither slope nor height error is known for each bed.

## Measured

Require smaller velocity RMSE and relative absolute error than Sturgeon's fixed roughness on matched observations, no family worsening by more than 5%, no difference in support, finite positive results and robust sign under slope and depth perturbation. Keep each matched subset separate. Formulae developed from these same measurements establish only retrospective fit. Measured roughness must be independent of the target. No claim of improved Bay predictions.

## Results

Changing whole-bed variation by 15% either way gave depth errors 12.39 and 12.59 mm, compared with 11.82 mm at the recorded values.

Replacing the full survey with its centerline measure instead gave 14.46 mm, above calibrated Manning at 14.10.

## Physics

The line may miss obstacles elsewhere in the cross section. Point accuracy and spatial representativeness both matter.

## Prediction

The model depends on the kind of topographic survey, even when its parameters stay fixed.

## Decision

Retain the survey distinction and do not substitute a line profile for full-bed information.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-exposure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-exposure-20261229.json)
