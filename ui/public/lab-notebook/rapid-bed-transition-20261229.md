# Can the transition between shallow obstacle flow and ordinary Manning flow be diagnosed at one point?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-transition-20261229.html) · Steep streams · 2026-12-29 · completed

Relative roughness at one discharge could not reliably select the flow regime.

## Question

The fixed two-fifths depth exponent improved the average but worsened the first block. Does the relative bed relief at a reference flow distinguish the two depth responses?

## Method

Use the same low and high one-point tests, controlling for a fixed width. Compare three transitions between the Manning depth exponent of 0.6 and the low-submergence exponent of 0.4. Use radius relative to three-dimensional surface relief, depth relative to grain size and effective sill-to-depth ratio from the energy branch. Ramp shallow-flow weight from one to zero as radius over relief moves 1 to 6 or depth over D84 moves 1 to 6, or use the estimated blocked fraction. Freeze these engineering scenarios without fitting to test cases. Keep all prior methods. All comparisons are exploratory.

## Measured

Require smaller depth RMSE and absolute bias in every block at both ends than the one-point Manning reference. Report sensitivity to classification at each end and show losses.

## Results

At the low reference, transitions based on whole-bed spread, grain size and inferred head gave depth errors 7.03, 7.46 and 6.85 mm. The constant shallow exponent gave 6.26.

The head-based transition still lost on the first block. It gave 4.13 against 3.50 mm going up and 3.29 against 2.25 going down.

## Physics

Relative submergence is a plausible continuous weight. A single roughness ratio cannot identify the arrangement of obstacles.

## Prediction

None of the reference weights solved the adverse first-block comparisons.

## Decision

Reject the one-dimensional regime switches as defaults.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-transition-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-transition-20261229.json)
