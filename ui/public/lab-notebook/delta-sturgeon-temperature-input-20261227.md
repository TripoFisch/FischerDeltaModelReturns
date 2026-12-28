# Are the temperature flags for sturgeon right on the right days?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sturgeon-temperature-input-20261227.html) · Biological sidecar and ecological modifiers · 2026-12-27 · completed

Better temperature estimates still missed 13 of 30 inflow days and all seven interior days outside the green sturgeon temperature range.

## Question

Do errors in the daily temperature forecast change the existing sturgeon temperature flags?

## Method

Apply the inclusive green sturgeon thermal interval and white sturgeon historical catch range from regions/sf-bay-delta/fishing.toml to each eligible paired daily mean. Compare the measured classification with each forecast. Score the range alone, independent of salinity, geography, season or other species filters.

## Measured

Report missed and false outside-range flags, balanced error if both statuses occur, counts and ordinary accuracy for each group and week. Compare only common support. Require lower balanced and ordinary errors in both groups than holding to support a claim, with at least ten actual days in each status and no adverse ordinary error. These checks cannot verify fish presence or endorse a fishing location.

## Results

Better temperature estimates still missed 13 of 30 inflow days and all seven interior days outside the green sturgeon temperature range.

Adding seasonal and shorter cycles raised false outside flags from nine to fourteen at inflows. Fading anomalies gave nine. White sturgeon had no outside days. In the broader short-cycle test missed inflow flags fell from 31 to 28 and false flags rose from 41 to 51.

## Physics

The configured temperature intervals are only one component of the fishing model.

## Prediction

Small average errors still cross important thresholds.

## Decision

Keep the current temperature flags. Check more seasons before revising them.

## Limitations

Two November starts qualify. The historical measurement clock cannot prove when observers first had the data. There is no matched outside forecast.

There are no fish observations in this comparison.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the current temperature flags. Check more seasons before revising them.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sturgeon-temperature-input-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sturgeon-temperature-input-20261227.json)
