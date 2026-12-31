# Which river misses come from the wrong level, the wrong swing or a late pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-loss-20261231.html) · Forecast scoring · 2026-12-31 · completed

At six of twenty Bay flow gauges, holding the last reading beat completed 14-day forecasts. Gridley had a sustained deficit and Sutter had the wrong tidal amplitude. The pattern changes at newer starts.

## Question

How much of river forecast error can timing explain and where are sustained flow errors more important?

## Method

Using published December starts, we split the mean squared flow error within each start into a sustained difference, a difference in swing and a remaining waveform term. We weighted them by verified samples and checked the identity to rounding precision. The test includes four comparison regions.

We also matched exact timestamps, dropped each station’s worst single pair as a sensitivity test, and looked for a timing signal on common targets by shifting the first two days by up to six hours in either direction. These shifts use actual future readings and can only describe the past.

## Measured

Per-station root mean squared flow error in cubic metres per second, fraction of squared error from each component, sample counts and the direction and maximum possible benefit of shifting forecasts against known targets.

## Results

At Sutter Slough, the full-window error was 45.37 m³/s against 18.05 for holding and 45.37 for DSM2. Swing amplitude accounts for 60% of squared error. The most recent completed 24-hour windows reverse this loss, 20.15 against 29.14 for holding. Nearby Steamboat still beats holding, with 24.83 against 100.48 in full windows.

At Gridley, 92% of squared error came from a sustained difference. The average shortfall was 6.85 m³/s and forecast error was 7.14 against 0.62. At Stevinson, 82% was a difference in average flow. The other losses were FSB, Tuolumne at Modesto and Yuba at Marysville. All six losses persist on exact timestamps and after removing one worst pair.

Across 21 stations, 8 lost in early three-day windows and 9 in later ones. On the newest elapsed day 9 lost, with the largest excess squared errors at Modesto, Marysville and Rumsey. Ten California rivers and Driel in the Netherlands passed the lag screen, but a persistent offset on a sloping flow can look like a timing error.

## Physics

The dominant errors differ between nearby gauges. A single change in propagation time is unlikely to explain all of them. Rechecking one pair cannot establish long-term instrument accuracy.

## Prediction

The results use several releases and overlapping historical windows. The 14-day and one-day sets differ in date and lead. No candidate was scored.

## Decision

Test whether prior forecast errors can separate slow water balance from fast local response using only observations available by forecast time.

## Limitations

These forecasts span December 2026 and several software releases. Forecasts share targets. Station error is not a measure of water or salt balance. The dates have been studied before, so this is a development check.

The raw frozen station snapshots and issue receipts remain private. No sealed evaluation dates were used.

## Reproduction

Run diagnose.py with river_memory_20261231 on the module path, the original frozen forecasts.jsonl, read-only 31 December 00 UTC observation snapshot and a new output directory. Check summary.json for the prediction digest and errors.csv for every station.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Test whether prior forecast errors can separate slow water balance from fast local response using only observations available by forecast time.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-loss-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-loss-20261231.json)
