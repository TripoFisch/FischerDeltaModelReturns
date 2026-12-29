# How well do the existing wide-channel methods describe obstacle flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-controls-20261229.html) · Steep streams · 2026-12-29 · completed

The same Sturgeon wide-channel law gave very different errors with different references.

## Question

Can a single drag estimate from a plane gravel bed represent nearby reaches containing boulders, wood, steps or weirs?

## Method

Use the actual Sturgeon wide_channel constructor with fixed Manning roughness 0.035 in SI, the plane-bed median calibrated value and the plane-bed median Chezy. Also fit Manning on the pooled plane and boulder observations as a control. Estimate velocity from measured mean depth and slope, and solve for depth independently if measured discharge per width is supplied. Withhold all weir, transverse-stone and log cases from fitting. Keep separate field and compiled flume studies by identifier. No score for a missing input. Use width one only for a stated unit-width calculation.

## Measured

Require smaller velocity RMSE and relative absolute error than Sturgeon's fixed roughness on matched observations, no family worsening by more than 5%, no difference in support, finite positive results and robust sign under slope and depth perturbation. Keep each matched subset separate. Formulae developed from these same measurements establish only retrospective fit. Measured roughness must be independent of the target. No claim of improved Bay predictions.

## Results

At the independent laboratory grade, fixed Manning roughness 0.035 gave 30.07 mm held depth error. Using the first two reference arrangements reduced that to 13.57 mm.

Across the first eleven calibration setups Manning roughness was 0.05787 and held depth error was 14.10 mm. The small reference Chezy fit gave 14.09 mm.

## Physics

Roughness strongly controls reconstructed depth at fixed discharge. The flume result is specific to its tested beds.

## Prediction

The calibrated controls are materially harder to beat than an arbitrary roughness. They use no target depth on the held bed.

## Decision

Retain fixed and calibrated controls side by side.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-controls-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-controls-20261229.json)
