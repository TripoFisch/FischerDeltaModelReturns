# Keeping river storage through missing inflows: more usable output, no measured accuracy gain

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-river-gap-state-uncertainty.html) · River budgets and transport · 2026-12-04 · completed

Explicit lower, held-input and upper forcing scenarios preserve river storage through missing inflow. On the June diagnostic, usable native predictions rise from 931 to 1,344 observations while matched RMSE stays essentially unchanged at 7.0113 m³/s. This improves state handling; it does not establish better forecasts or a calibrated uncertainty range.

## Question

Can we retain physically accounted river state through missing tributary measurements without silently treating assumptions as observations or resetting the entire river?

## Method

Freeze the plan before any candidate score at 2026-12-05T00:47:15Z, December 4 locally. Keep the earlier strict screen, source parser, exact coupled storage integrator and geometry coefficients unchanged.

Use the previously scored July 25 window as a numerical control. Require complete forcing over history, scoring and padding, then hide fixed 1-, 6-, 12- and 24-hour Feather-inlet blocks. Compare against the identical unmasked model trajectory, not field truth.

Fix upper forcing scenarios at two or four times the pre-origin 72-hour source maximum, with the declared floor and last-known-value safeguard. During unknown input, use zero for the lower scenario and the last known input for the point scenario. Never cap observed inputs.

Initialize once from common complete support, retain the original initial warmup, then propagate every scenario through the same conservative cascade. Do not reset known upstream storage after later gaps.

Evaluate June 17, the earliest already inspected June pulse origin with complete Wilkins and more than 99.9% Verona support. Its new model outcomes were unscored, but its support and waveform had been inspected. Compare all eight prior controls plus retained state on identical native and retrospective Godin support.

Save full trajectories, source and code hashes, declarations, every score and water ledger. Independently recompute metrics and filters from saved arrays; retain all failed timing gates.

## Measured

Artificial omitted-input bound violations, containment of the unmasked model, interval widths, held-input error and prediction availability.

Real common-support RMSE, MAE, bias, volumes and timing eligibility; separate own-support scores to prevent comparing different samples.

Water-budget closure, explicit source-cap violations, forcing-only observation inclusion, four focused tests and bounded compute resources.

## Results

The July full-history gate passed. All eight duration/cap cases contained the unmasked model at all 1,344 score samples with zero omitted-source bound violations. These are four omissions under two assumptions, not eight independent events.

Strict output availability falls to 996, 976, 952 and 904 native samples for 1-, 6-, 12- and 24-hour omissions; retained state has 1,344 throughout. Held-input RMSE against the unmasked model is 0.013, 0.077, 0.158 and 0.247 m³/s respectively.

The largest artificial forcing-only widths range from 423 to 1,091 m³/s. They fall below the declared 1% baseline threshold 2.75–3.25 hours after the missing block, compared with about 85.8 hours of whole-chain warmup. This is interval-width recovery, not a real-error guarantee.

On June 17, native usable predictions increase from 931 to 1,344; filtered predictions increase from 144 to 318. The equal-support comparison has 882 native samples over 219.75 covered hours and 130 filtered samples over 128 hours of a 336-hour window.

Absolute strict-storage versus retained-state native RMSE is 7.01128 versus 7.01141 m³/s; filtered RMSE is 3.54808 versus 3.54829. The strong old central anchored control scores 6.10719 native and 2.10148 filtered. This experiment does not select a superior new route or offset.

Real forcing-only bands have mean widths 10.53 and 21.06 m³/s and maxima 288.89 and 577.78. Only 4.24% and 4.39% of observations fall inside them because other model and measurement errors are omitted. One known inlet knot exceeds the frozen two-times cap and is left uncapped.

All matched crest and recession metrics remain censored. Completing a point series with assumed inputs does not retroactively validate the strict upper travel-time cohort.

Independent arithmetic checks passed for all 18 matched score rows, eight artificial cases and 46 stored ledger records. The largest accumulated stage residual is 0.00000360 m³. Four tests passed; the complete job used 2.516 CPU seconds and peaked at 147.3 MiB. The worker was restored and weather collection remained active.

## Physics

Retaining known storage while explicitly propagating uncertain inflow is a sound state-handling improvement. Water accounting remains conservative. The bounds are conditional on specified inflows and the unchanged model; they do not guarantee all physically possible states.

## Prediction

There is no material matched point-accuracy gain in the real diagnostic. July tests establish numerical state behavior under fixed omissions, not storm skill. The forcing-only intervals are not calibrated probabilities, total forecast ranges or a 14-day forecast claim.

## Decision

Keep the research capability and complete receipts. Do not promote held-input values or these intervals as operational forecasts. Future tests must include operations, weather, initial-state, measurement and structural budget uncertainty and additional independent events.

## Limitations

July is reused and relatively steady. June was selected from previously inspected support, uses observed future boundary conditions and is a conditional diagnostic rather than an issued-forecast holdout.

The assumed recent-maximum caps can fail; known observations are never truncated. Unknown initial state, geometry error, missing laterals and measurement error are outside these intervals.

Retrospective Godin filtering uses surrounding data and does not represent an available-at-origin forecast operation. Actual target gaps remain unfilled.

Own-support RMSE values use different cohorts and cannot demonstrate a gain or regression. Flood-wave timing and pollutant-particle travel remain distinct; no spill coefficient changed.

The proposed Maryland active-volume experiment was deferred to a later tranche. No new result from it is claimed.

## Reproduction

Run python -m pytest -q python/tests/test_river_support.py, then tools/validation/river_support/run.py with the frozen April data, independent observation cache and a new output directory.

Plan SHA256: f7bf7e18c3b386b1445c27d7a7910a1352dc7bbb2f2eb526df3d191543986d4b. Results SHA256: 00e4ea4c08f8bc0735b001e350f7e3f2fb6348c1d60035288fb47762fc3f6f18. The public compact receipt contains all scores, exact source closure, numerical budgets and independent audit.

Complete arrays and execution receipts are retained under /srv/fdmr-compute/research/whole-system-20261204c/results/river-support; trajectories SHA256: 213e55d2d8ec811c76f20de4a80edee74b23745a01d44cac5a198337a34162f1.

## Record history

- 2026-12-04 · Plan frozen at 2026-12-05T00:47:15Z, December 4 locally, before new candidate scoring. Full-history control gate added before scoring after independent review.
- 2026-12-04 · Bounded compute completed at 2026-12-05T00:56:30Z, December 4 locally. Final notebook page written after saved-array arithmetic audit and separate scientific review. Earlier strict results remain unchanged.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-river-gap-state-uncertainty.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-river-gap-state-uncertainty.json)
