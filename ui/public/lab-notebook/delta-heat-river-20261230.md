# Carry the recent river temperature cycle through the Delta

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-river-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The recent temperature estimate improved the September 18 Rio Vista replay. Across all seven dates the gain disappeared. Every station's average temperature error increased.

## Question

Does the six-hour temperature estimate improve water at downstream Delta stations?

## Method

Use the identical source predictor for the entire available forecast horizon. Leave prior water, the warmup, drainage and weather unchanged. Reproduce the ordinary solver exactly and score on the earlier measurement clocks.

## Measured

Compare the identical station, date and lead records used in the previous source transport test. Check against holding where observed, and retain the previous station and Rio Vista safety checks.

## Results

Fourteen full water calculations reproduced the earlier seven controls and supplied a matched comparison on 50,954 thermometer readings. Keeping the original source temperatures gave 1.032°C error. Updating the incoming daily and tidal cycles around a six-hour temperature estimate gave 1.041°C.

The first hour was unchanged and both methods averaged about 0.896°C on day one. On days 2–7 error fell from 0.8881 to 0.8875°C. In the second week it rose from 1.081 to 1.099°C. The verified weather series ended after 332 to 334 hours.

The updated source temperatures won two of seven dates. Every station's average increased. The overall loss persisted when any one date was left out.

At Rio Vista on September 18, error fell from 0.221 to 0.184°C. Mean bias changed from 0.069°C too warm to 0.033°C too cold. Across all dates Rio Vista error rose from 0.451 to 0.463°C.

On the 50,345 readings that had a prior measurement for comparison, the original and updated calculations missed by 1.015 and 1.024°C respectively. Holding the most recent thermometer reading gave 0.847°C.

All changes began after issue. The preceding water calculations matched exactly. The largest relative heat budget residual of the updated water was below 0.000000004.

## Physics

The six-hour estimate changed incoming heat. Its influence was small at the internal stations in the first week and larger later. This experiment changes the sources together. It cannot attribute the response at one downstream location to a single river.

## Prediction

Improving the first week at the source gauges did not improve both first-week checks inside the Delta. The second week lost accuracy, including at inland stations.

## Decision

Reject the source replacement. Check which parcels actually reach interior gauges, and whether the measured source temperatures represent their incoming water, before revising the boundary forecast.

## Limitations

Seven historical development starts were used to select this diagnostic. The archived readings were retrieved later. Results do not establish issued forecast skill.

## Reproduction

Use the frozen gauge archive and same seven cases as the earlier boundary and water studies.

## Record history

- 2026-12-30 · Registered a downstream diagnostic after the first-week improvement at the input stations. No solver result from this new predictor had been examined.
- 2026-12-30 · Completed all seven paired downstream replays and rejected the change after checking every site and both weeks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-river-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-river-20261230.json)
