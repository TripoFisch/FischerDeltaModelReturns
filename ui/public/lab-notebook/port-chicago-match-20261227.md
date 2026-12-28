# Where does the Port Chicago comparison with DSM2 fall short?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/port-chicago-match-20261227.html) · Forecast verification · 2026-12-27 · completed

Port Chicago’s 757 first-group forecasts covered just 255 measurement times. Root mean square error was 3,316 µS/cm for Sturgeon and 3,313 for DSM2. Their disagreement was only 38.

## Question

How much of the apparent December loss to DSM2 at Port Chicago survives pairing by issue, time and lead, and how much is shared by both?

## Method

Use only scored December 11–25 2026 replay records in the thirty-first scorecard, excluding short checks and any forward tests. Match publication/issue, valid hour, observation, quantity and site exactly. Keep first and later cycles and lead groups separate. Compare the latest retained solver, DSM2 and the last known reading when archived. Repeat at Mallard Island and Martinez when available.

## Measured

By original cohort, count records, independent timestamps, matched RMSE, paired squared-error difference, systematic bias and model disagreement. Check sensitivity to giving one vote per measured time and to excluding one issue date at a time. Count missing baselines. Report whether the loss is robust under these simple choices.

## Results

Port Chicago’s 757 first-group forecasts covered just 255 measurement times. Root mean square error was 3,316 µS/cm for Sturgeon and 3,313 for DSM2. Their disagreement was only 38.

Sturgeon lost nine of ten repeats omitting one start date. Counting every measured instant equally flipped the narrow loss. Both middle groups favored Sturgeon. Later starts favored DSM2.

## Physics

The models share a much larger error than their difference. Bias changes sign with the period.

## Prediction

The original ranking depends on which forecasts of the same tide get more weight.

## Decision

Keep the original score and report sensitivity to repeated tides.

## Limitations

No complete prior reading at any of these three sites. Overlapping historical water replays cannot verify a new issue.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the original score and report sensitivity to repeated tides.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/port-chicago-match-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/port-chicago-match-20261227.json)
