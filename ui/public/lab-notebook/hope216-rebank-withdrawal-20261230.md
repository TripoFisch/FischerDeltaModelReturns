# What net loss would the April flooded areas allow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-withdrawal-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A simple net-loss range can reconcile pooled April counts but no single rate satisfies both spatial halves on both dates.

## Question

Can sensor disagreement explain the apparent change in drainage when the earlier level, storage geometry and observation footprint are held fixed?

## Method

This analysis is a retrospective diagnosis. Keep only the previously checked New Hope 1985 dry controls and 1986 March through May images. Use the original independent issue level in each training half and compare the opposite target cells. Freeze the conservative camera overlap matrix and the mapped storage curve. Do not use any analogue outcomes or import any new measurements. Never feed a fitted rate into a forecast, geometry or candidate score.

For each pixel, sort the physical activation heads of contributing rectangles by elevation. Determine the first head at which their covered area exceeds half a pixel. Convert the required head to mapped threshold volume. At each issue volume and elapsed time that gives the net constant loss rate where this pixel would turn dry. Check every previous binary prediction against that order statistic. Test ties, unreachable targets, zero and negative rates, bounds on loss, and unequal source weights.

On common support the count of certain wet samples is a lower limit and that plus indicator disagreements is an upper limit conditional on agreement being trustworthy. Invert these two integer counts into the interval of hypothetical constant net loss compatible with observed area. Keep open and closed endpoints, use no artificial tolerance at tied steps, preserve empty sets and unbounded rates, and report the nonnegative subset. Retain the earlier masks, buffers and third sensor on 6 April. Compare the fixed proxy and the prior-loss proxy against this interval separately for each half. Check a common rate across the two halves and across dates. Use May only to describe censoring where sole-label evidence cannot support an ambiguity range.

## Measured

Report the interval in cubic metres per second and conditional support, test specific prior predictions and compatible counts directly, and preserve intervals that cannot be identified. No pump operation, estimate of actual discharge or unmeasured vertical datum correction may be inferred.

## Results

On common two-label support the 6 April count allows about 8.52 to 9.06 cubic metres per second. The 22 April range is about 8.47 to 8.66. The combined intervals overlap near 8.52 to 8.66.

Requiring each spatial half to agree separately leaves about 8.77 to 8.92 on 6 April and 8.56 to 8.57 on 22 April. These intervals do not overlap. The other cloud-margin check also separates the two ranges.

Adding the third indicator on 6 April broadens the pooled range to about 7.33 to 9.08. The illustrative 8.495 comparison enters that wider range. The earlier inference of 0.13 and 2.42 in the two halves still falls short.

The weighted activation thresholds recover every prior area-based wet classification. Tests cover tied activation, unreachable counts, unequal weights, negative net loss, full depletion and 168 interval-membership decisions.

## Physics

These are conditional constant net losses compatible with a count, assuming the fitted issue level, terrain and visible-area interpretation. They do not tell us what pumps did or how water left the tract.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Use the inverse range only to diagnose the preceding-loss discrepancy. Do not assign an emergency outflow or calibrate a future run using these outcomes.

## Limitations

The calculation treats net loss as constant, holds the issue stage fixed and uses target observations to diagnose allowable rates. Rain, evaporation, seepage, river inflow, breaches and pumping remain indistinguishable. A dispute interval accounts for label differences, not errors common to both labels.

Rates are rounded in prose. The receipt uses a closed lower endpoint and open upper endpoint. A single May label over near-empty ground cannot give a credible uncertainty range.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:25:14.775197+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-withdrawal-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-withdrawal-20261230.json)
