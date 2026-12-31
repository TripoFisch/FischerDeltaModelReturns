# Can a large shared change in upstream flow improve a future Delta salt estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-river-forward-20261231.html) · Forecast verification · 2026-12-31 · running

The selected rule changed 40 future targets at Mossdale. At Freeport one upstream response could not be established, so the rule made no change. The estimates are registered and awaiting observations.

## Question

Can the candidate that passed the historical screen at Mossdale improve a previously unscored forecast at both Mossdale and Freeport?

## Method

Use the pre-existing December 31 04:45 UTC issue. Demand an exact reconstruction of all three preceding locks, preserving common observation clocks and publication times. Use only earlier logged history and the original non-Delta flows shared by the two models. Require the same published run, release, upstream reaches, matching station and measurement units. Reject any ambiguity in earlier receipts. The preceding envelope estimate at Freeport must be identical to its earlier slow estimate for this start. Mossdale was outside the previous four-station test and retains its previous slow estimate.

Use the existing two-gauge rule, taking the smaller signed change when both upstream stations agree. The primary candidate is the excess rule from delta-river-turnover. Only a signal larger than the historical median change in 25-hour conductivity means can move it toward the new estimate. Freeze every upstream and turnover alternative at the same time, including the two level controls. Keep all other stations unchanged. Write an independent digest before noon UTC on December 31 and never replace any previous file. Count changes even when there is no measurable effect. Do not examine any new observations before the first half-day boundary after the full window on January 14, 2027 at 12 UTC. Require targets and measured times strictly later than the lock deadline.

Require all days 2–14 at both sites. Require the excess estimate to beat the original Sturgeon forecast, DSM2, the previous slow estimate and holding in both median station RMS error and pooled mean absolute error over those days and day 14 separately. Require a strict improvement over the earlier slow estimate at Mossdale and a loss of at most ten percent against it at Freeport for both windows. An unchanged primary forecast at Mossdale cannot prove a gain. Include all alternatives and coverage regardless of the result. A positive result would justify more launches only.

## Measured

Forecast support, altered estimates, archive integrity and future paired station errors by lead with exact-time support.

## Results

All three earlier forecast files reproduced exactly. Both conductivity stations had 28 supported blocks. The earlier records ended 3 hours 45 minutes before issue for the San Joaquin comparison and 5 hours 30 minutes before issue for the Sacramento comparison.

The fourth file closed at 11:45:21 UTC with 89 eligible targets per station. The primary alternative changed 40 of 178 possible estimates, all at Mossdale. The upstream lags there were five and three 25-hour blocks.

Two synthetic checks passed. The file digest is 6b371f130ae92c61816433303aec2201a53e3c2dc5c9352ef6c0ce886b8c973a.

## Physics

The earlier response times differed between stations. The working hypothesis is that distinct flows on the two rivers limit when we can infer a change. No actual travel time has been verified.

## Prediction

No outcomes have been examined. Only a measurement after the lock deadline can test the proposed estimates.

## Decision

Keep the future estimates sealed. A gain on this launch can justify further prospective tests only.

## Limitations

This is an extra calculation from a single issue, with the same partial first day as the three earlier locks. It cannot establish season-to-season performance.

These are test estimates at sensors. They do not alter the mass, flow or conductivity of any modeled channel.

## Reproduction

Use the instructions in README.md to verify the four prediction files and grade against one settled snapshot on or after January 14, 2027 at 12 UTC.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the future estimates sealed. A gain on this launch can justify further prospective tests only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-river-forward-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-river-forward-20261231.json)
