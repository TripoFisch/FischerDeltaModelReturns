# Are the daily error comparisons using the right forecasts and the same readings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-pairing-20261230.html) · Forecast verification · 2026-12-30 · completed

The calendar used the held reading to draw a bar even when the score compared the original estimate. Stations without the chosen baseline could change the displayed errors.

## Question

Are the daily error comparisons using the right forecasts and the same readings?

## Method

Use known errors for each estimate. Inspect the station and lead summaries for the same issue and target.

## Measured

Compare skill, pair counts and the two errors displayed for matching observations.

## Results

For a model error of 2 and a source error of 4, skill was correctly 0.5. The displayed comparison error was 1 before the repair and 4 afterward. Holding the last reading still gave 1.

Adding a station without a source comparison previously changed the displayed model error from 2 to 51 and doubled the count. The repaired comparison keeps 2 and 24 observations. Raw error still includes both stations.

With six matched readings out of 24 the comparison shows six. The model error for all 24 is no longer compared with the six-reading baseline. Separate bars are unavailable on this subset.

All 77 viewer tests passed after restoring the date key. Chromium verified both controls and the existing four tidal histories.

## Physics

Only the handling of existing forecast errors is under test.

## Prediction

No field performance is inferred.

## Decision

Retain the comparison repair. Preserve each recorded score. Draw the pair of error bars only when the observations match.

## Limitations

Synthetic records test aggregation and labels only.

## Reproduction

Run the Node and offline Chromium checks in the linked methods using the synthetic rows and local calendar fixtures.

## Record history

- 2026-12-30 · Registered the controls before running the comparisons.
- 2026-12-30 · Retain the comparison repair. Preserve each recorded score. Draw the pair of error bars only when the observations match.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-pairing-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-pairing-20261230.json)
