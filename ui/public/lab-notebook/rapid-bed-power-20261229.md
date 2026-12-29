# Can a variable resistance law represent low submergence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-power-20261229.html) · Steep streams · 2026-12-29 · completed

Measured whole-bed variation helped some beds but missed others.

## Question

A shallow rough stream may not follow the same depth exponent as a deep channel. Does switching regimes improve flow speed?

## Method

Use Ferguson 2007 fixed variable power with D84, and Chen 2020 with independently reported centerline height variation, as alternatives. Also report Chen 2025 bed-height formula separately as a previously fitted diagnostic, not a blind prediction. Fit another two-parameter positive variable-power formula only to Tsinghua plane and boulder data using bed-height variation. Compare on the withheld obstacle types and separate steep-stream sets. Preserve independent and previously fitted comparisons.

## Measured

Require smaller velocity RMSE and relative absolute error than Sturgeon's fixed roughness on matched observations, no family worsening by more than 5%, no difference in support, finite positive results and robust sign under slope and depth perturbation. Keep each matched subset separate. Formulae developed from these same measurements establish only retrospective fit. Measured roughness must be independent of the target. No claim of improved Bay predictions.

## Results

At fixed grade the fitted variable-power model reduced depth error from 14.10 to 11.82 mm and velocity error from 0.0573 to 0.0533 m/s against calibrated Manning.

The first held group instead worsened from 8.97 to 14.81 mm. The fixed-grain version gave 16.50 mm overall. The published fitted version gave 16.81 mm on overlapping data.

## Physics

Resistance that varies with relative submergence is plausible. Its fitted coefficients did not identify every type of control.

## Prediction

The average improvement was not stable across arrangements. The published model is not an independent benchmark here.

## Decision

Keep the mechanism in research and reject general substitution.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-power-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-power-20261229.json)
