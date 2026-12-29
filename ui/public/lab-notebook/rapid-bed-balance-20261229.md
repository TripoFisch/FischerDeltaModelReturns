# Does a resistance method recover depth when flow is prescribed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-balance-20261229.html) · Steep streams · 2026-12-29 · completed

The numerical flow inversions behaved well. Agreement with the physical measurements remained a separate test.

## Question

Can the same method that predicts laboratory velocity be used to reconstruct water level for a prescribed discharge?

## Method

Use measured unit discharge as input only if independently known. Otherwise check round-trip capacity, positive speeds, monotone flow versus depth, regular shallow and deep limits and continuity. Compare to held Tsinghua measured depths only if actual discharge is identified. Other reconstructions from measured velocity times measured depth must be labeled diagnostics, with the dependence explicit.

## Measured

Require strict monotonicity and relative round-trip flow error below one in a million. Reduce depth error and absolute bias on the same test groups. Never count flow reconstructed from measured area and velocity as independent discharge.

## Results

All eleven closures had positive, increasing capacity from depths of 0.5 mm to 2 m. Maximum relative flow error after inverse solution was below 2.1 × 10⁻¹⁵.

At prescribed laboratory discharge the fitted bed law had mean signed depth error −0.82 mm against −6.23 mm for calibrated Manning. The first block overestimated depth by 10.59 mm.

## Physics

Conservation at the supplied section is a numerical requirement. A consistent calculation can still have the wrong resistance.

## Prediction

Numerical correctness was supported. The measured test did not support a uniform replacement.

## Decision

Retain the checks as experimental safeguards.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-balance-20261229.json)
