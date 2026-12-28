# How far does the last air temperature carry the marsh forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marsh-held-air-20261228.html) · Biological sidecar and ecological modifiers · 2026-12-28 · completed

Repeating measured air gave week-two daily RMS errors of 2.097 and 1.628 °C against 1.404 and 1.045 with the seasonal water comparison.

## Question

Can local air and water observations from before issue improve forecasts of the water's daily temperature?

## Method

Repeat the most recent 24-hour air mean through the horizon. Also test that same air mean with the regional seasonal change estimated by the six eligible interior water thermometers as a proxy trend, following the same three-donor minimum and fitting rules. Use the prior day's water as the initial state. Verify that predictions are invariant to all changes after issue.

## Measured

Require at least 20 supported starts, lower daily RMS and MAE than holding and the seasonal water estimate overall, in week two and on day 14, no band more than five percent worse, fewer missed outside events and no additional false warnings in both branches. No operational use without independently verified weather forecasts.

## Results

Repeating measured air gave week-two daily RMS errors of 2.097 and 1.628 °C against 1.404 and 1.045 with the seasonal water comparison.

Shifting air by the seasonal change still missed every week-two outside-range case at both sites.

## Physics

Estimated heat transfer was positive across the 25 starts at both stations.

## Prediction

Neither prior-only air treatment passed.

## Decision

Reject repeating the last day's air for the fortnight.

## Limitations

Only one autumn with repeating target days. No complete issue-time weather, DSM2 or full-model sequence. This measures environmental inputs only.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Reject repeating the last day's air for the fortnight.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marsh-held-air-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marsh-held-air-20261228.json)
