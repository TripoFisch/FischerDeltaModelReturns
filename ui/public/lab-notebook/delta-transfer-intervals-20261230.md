# Would historical error ranges contain the next measured water temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-intervals-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

An intended 80% range covered 76.4% of the next four windows' readings. It was narrower than the fallback range and scored better overall, but covered only 51.3% of readings on one start.

## Question

How often would an 80 percent temperature range inferred from earlier periods have covered the next readings?

## Method

Train intervals in order on fully elapsed earlier windows, separately by lead. Check local-history and model-disagreement alternatives against holding and fallback.

## Measured

Coverage, width and interval score across gauges, windows and the incomplete last day.

## Results

The first three completed windows supplied the earliest training set. Each later start used only past periods ending at least 26 hours before issue. The four target windows had 26,382 readings. None of the earlier training measurements had verified timely retrieval in this archive.

The main range covered 20,166 of those readings. Its mean full width was 1.56 °C against 1.90 for holding and 2.97 for fallback. Their coverage was 76.4%, 53.4% and 81.1% respectively. The interval scores were 2.35, 4.96 and 3.76 °C. Lower scores reward narrower ranges while charging for misses.

Coverage was 78.0% on day one, 72.7% on days two through seven, 80.5% on days eight through thirteen and 73.5% on the incomplete last day. Mean widths grew from 0.64 to 2.38 °C. Beldon Landing was covered only 58.5% of the time. Turner Cut reached 93.7%.

Separate local ranges covered 73.1% overall. Scaling by model spread and recent variability covered 87.4% but increased full width to 2.86 °C. The scale calculation initially scored the scale itself as an error. That lookup was corrected, a counterexample added and the scores recomputed.

## Physics

Historical spread describes disagreement with a thermometer. It includes uncertainty in forcing, observations and the representation of the channel.

## Prediction

No interval met all coverage and width rules. Differences between dates were much larger than the overall average suggests.

## Decision

Do not publish the ranges as calibrated forecast uncertainty. Accumulate verification from genuinely archived issues and measured arrival times.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

The four windows reuse data already seen during model development. Adjacent observations are correlated. Chronological ordering by measurement time cannot establish historical availability.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Do not publish the ranges as calibrated forecast uncertainty. Accumulate verification from genuinely archived issues and measured arrival times.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-intervals-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-transfer-intervals-20261230.json)
