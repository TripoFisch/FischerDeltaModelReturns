# Is the apparent drag improvement stable under repeated measurement choices?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-boundary-stability-20261229.html) · Physical flume · 2026-12-29 · completed

The apparent obstacle gain was reproducible, but the coefficient was not identified inside its allowed range.

## Question

The new obstacle and floodplain-fraction model reaches the upper drag bound. Does this invalidate the gain on unseen geometries?

## Method

Use the UK transfer calibration A4,A2,A7 only. Resample distinct measured training flow groups with replacement inside each lower, middle, upper third and section. Keep all repeated rows with their original flow. Paired seed 20261229, 256 replicates. Hold the seven challenge geometries fixed. Keep original bounds for divided, shared and area-scaled pressure candidates. Also impose fixed drag values 0.003, 0.03, 0.1 and 0.25 as sensitivities. Report held depth, discharge, velocity and width error ratios, coefficient percentiles, convergence and fraction hitting bounds. Record the fraction of replicates better than divided banks. Do not treat these as independent station uncertainty or enlarge the fitting range.

## Measured

A bound optimum or a station where shared gains do not generalize precludes a broad physical decision. No retuning on these results. A field comparison requires frozen choices and an independent question.

## Results

In 256 stratified recalibrations the median transfer depth error was 2.61 mm for obstacle drag weighted by bench water, 3.47 mm for shared exchange and 8.03 mm for divided banks.

The weighted fit hit the upper limit 255 times. The one-sided A6 section lost to divided banks every time. The central 90% of pooled errors was 2.39–2.85 mm at fixed challenge sections.

## Physics

The resampling tests sensitivity to the measured training flows. It cannot establish an intrinsic drag coefficient or quantify whole-river uncertainty.

## Prediction

The pooled result was better in all repetitions but the A6 loss was equally consistent.

## Decision

Do not enlarge the allowed range or promote the boundary optimum. Pursue the missing mechanism.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-boundary-stability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-boundary-stability-20261229.json)
