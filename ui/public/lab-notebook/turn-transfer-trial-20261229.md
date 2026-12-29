# Can a seven-day rehearsal choose a safe turning forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-trial-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Choosing a turning forecast on the week before launch did not prevent the Cape Henlopen loss.

## Question

A short blocked test before the start could help distinguish a repeatable turn from a fit specific to those weeks.

## Method

Fit joint, spin and the determinant between daily and twice-daily modes to the first 21 historical days only. Compare on the last seven historical days with the same flood direction. Use one hard choice between joint and spin, one fractional mixture minimizing historical squared error between these two and one choice among the three. Keep joint on ties or below 80% paired coverage of the rehearsal. Then refit the chosen rule to all 28 historical days before producing the 14-day test.

## Measured

Reuse the primary 14-day metric, directional checks, last day and first five days on each of four cohorts. Require no cohort loss, no site loss above 5% and fewer false alarms without fewer correctly oriented hits relative to joint. No fit to a target site’s future, no site exceptions, no deployment.

## Results

With two choices the rehearsal picked the rotating estimate at 22 instruments and the original at eight. Adding the daily interaction made the tally 12 rotating, 11 interaction and seven original. Both choices retained the 5.23% worst loss.

A fractional combination reduced the worst loss to 4.27%. Its mean errors were 9.780, 7.324, 8.588 and 9.331 cm/s across the original 14, next six, later Bay four and later external six. All were below their corresponding shared slack means.

On the latest Bay group the fractional rehearsal added seven signed detections and removed two false alarms. On the six new external stations it lost one correct call and introduced four false alarms. External final-day error rose from 10.371 to 10.455 cm/s.

## Physics

Forecasting one earlier week tests short-term stability. Its tide range may differ substantially from the following fortnight.

## Prediction

The rehearsal helped average velocity but did not offer a reliable way to choose between competing reversal estimates.

## Decision

Reject an automatic switch based on one earlier week. Retain the unsuccessful choices as controls.

## Limitations

Reopen all 30 primary NOAA records for development only. Keep the previously sealed comparisons as the test record. No USGS, flume or DSM2 comparison here. Forecasts use history from before launch only. Reject retrospective fixes for release.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-trial-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turn-transfer-trial-20261229.json)
