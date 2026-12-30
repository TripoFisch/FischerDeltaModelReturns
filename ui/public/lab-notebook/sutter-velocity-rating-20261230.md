# Does the velocity signal itself lose the tide at Sutter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-velocity-rating-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The smaller Sutter tide is visible in velocity itself, before converting the signal to discharge.

## Question

Is the seasonal difference in measured discharge compatible with the measured velocity and level or is it introduced during conversion to flow?

## Method

On the original unmodified paired sensor clocks, keep the measured velocity as an index, not a guaranteed cross-section mean. Compute the 12.4206 h velocity oscillation, full-range signed associations and strong sign disagreements. Estimate a linearized rating from the first 7 days of September only, Q = a + b h + c v + d hv with h centered on the September training mean. Compare against an origin-constrained velocity-only rating and a first-week mean. Do not deploy the rating. Test the second September week plus both later starts without refitting. If training support or field ranges are insufficient, report that.

Quantify cross-date errors separately inside the training ranges of level and velocity and outside. Report median discharge-to-velocity ratios away from slack (|v| ≥ 0.1 m/s) as a provisional effective area, never infer bed depth. Count demonstrably unsupported comparisons and preserve failed cases. Report reversed velocity and discharge, clock and original evidence limits. Validate with known synthetic area and bias.

## Measured

Velocity amplitude, provisional ratios, coverage, bias, RMS and directions.

## Results

The Sutter twice-daily velocity amplitude fell from 0.123 m/s in September to 0.080 in October and 0.076 in November. Steamboat rose from 0.279 to 0.302 on the first two starts. November is too sparse there for the harmonic check.

With coefficients frozen after 672 September samples, adding level and its product with velocity cut Sutter discharge reconstruction error from 4.99 to 1.52 m³/s in the next week, 3.96 to 2.29 in October and 2.74 to 1.63 in November. In November 964 of 1,263 points were outside the September ranges.

The same test at Steamboat went from 9.39 to 5.61 and 11.66 to 9.68 m³/s. Its 350 November pairs went from 14.21 to 9.85. Median Sutter discharge divided by speed away from slack ranged from 254 to 259 m².

## Physics

A stable conversion can explain much of the published relationship. A common velocity source makes this a test of internal consistency only.

## Prediction

These retrospective records are useful for diagnosing the tide. They do not demonstrate an issued forecast or an independent model victory.

## Decision

Do not use the fitted relation for forecasting or replace physical section dimensions. Prioritize the cause of the seasonal change in current rather than changing the rating.

## Limitations

Both records may share measurement hardware or a rating. Regression is diagnostic and cannot prove physical gain or validate a gauge.

## Reproduction

Follow tools/validation/sutter_meter_coverage_20261230/README.md. Check the input digests before interpreting any new publication.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Kept the first September week as the only fitting interval, reported support beyond the fitting ranges and checked the estimator on synthetic data.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-velocity-rating-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-velocity-rating-20261230.json)
