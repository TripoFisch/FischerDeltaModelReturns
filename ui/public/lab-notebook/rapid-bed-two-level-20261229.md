# Can two measured flows determine a portable local exponent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-two-level-20261229.html) · Steep streams · 2026-12-29 · completed

Two surveyed levels made a local depth exponent useful, with an important exception.

## Question

Many gauges have a few surveyed visits per year. Can a second depth anchor prevent the large single-point extrapolation errors?

## Method

At each Tsinghua setup use the two smallest measured flows and withhold all higher flows, then use the two largest and withhold all lower flows. Compare fixed 0.6 and 0.4 slopes with geometric-mean calibration, a locally fitted log-depth power, a physically bounded 0.2–0.8 exponent and a reliability-weighted exponent drawn toward 0.5 under a 2 mm depth noise assumption. Keep clipped and raw slopes and retain precision perturbations of the reference measurements by opposite 2 mm shifts. Compare with a one-point method on exactly the same targets. Keep fitted information cost visible.

## Measured

Require lower absolute and squared depth errors at both high and low targets, no serious block regressions, positive flow response and stability to an input shift. No use of a target depth in training. Run identical frozen methods on independent Bay data only if the geometry supports that check.

## Results

For the 66 higher-flow targets, uncertainty weighting reduced error from 9.89 to 3.62 mm. Lower-flow error fell from 7.42 to 4.03 on the corresponding reverse test.

For beds 12–20 the higher-flow error rose from 3.04 to 4.39 mm. Opposite 2 mm shifts could make two raw local exponents nonpositive in the reverse test.

## Physics

Two anchors can constrain a slope. Nearby measurements and uncertain depth can still produce a physically misleading exponent.

## Prediction

Regularization reduced sensitivity but did not eliminate losses in the first group.

## Decision

Take the local weighting idea to independent field checks. Do not adopt the fitted flume exponents at Bay gauges.

## Limitations

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_rapids.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rapid-bed-two-level-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rapid-bed-two-level-20261229.json)
