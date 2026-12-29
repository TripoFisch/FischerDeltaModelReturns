# Can topographic protrusions supply an extra drag term independent of bed skin friction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-drag-20261229.html) · Steep streams · 2026-12-29 · completed

Adding frontal resistance improved one metric without correcting the full response.

## Question

A roughness law based only on grain size cannot represent the effect of a step or a jam. Does the variance beyond the grain scale predict extra drag?

## Method

Compare three exploratory SI laws on the same 1–11 calibration and 12–44 held setup split. Use the actual Sturgeon fixed-width Manning as baseline. Define protrusion as sqrt(max(sigma3 squared minus the squared median sigma3 in ranks 1–2, zero)). Fit one nonnegative coefficient to added squared-drag terms proportional to protrusion over radius and its square on top of Ferguson's grain resistance. Also test a reduction in flowing depth by a fitted fraction of protrusion, capped at 80% of the measured depth, recomputing radius for that section. Derive bulk velocity on the full water area. Fit against the development velocity, retain the same parameters for both slope choices and solve for depth at measured flow. Require monotonicity and no invalid states.

## Measured

Require smaller velocity RMSE and relative absolute error than Sturgeon's fixed roughness on matched observations, no family worsening by more than 5%, no difference in support, finite positive results and robust sign under slope and depth perturbation. Keep each matched subset separate. Formulae developed from these same measurements establish only retrospective fit. Measured roughness must be independent of the target. No claim of improved Bay predictions.

## Results

The quadratic extra-drag term reduced held depth error from 14.10 to 12.79 mm against calibrated Manning. Linear drag gave 14.34 and displaced depth gave 15.24.

Velocity error instead increased from 0.0573 to 0.0645 m/s with quadratic drag. Lowering grain size by 15% raised the depth error to 14.68 mm.

## Physics

Bed-height variance alone does not determine whether flow crosses a feature or passes around it.

## Prediction

The alternative drag laws did not meet the combined score and sensitivity conditions.

## Decision

Reject these terms as general corrections.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-drag-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-drag-20261229.json)
