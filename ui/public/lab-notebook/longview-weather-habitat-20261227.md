# Does weather improve the daily habitat band for Columbia Chinook?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/longview-weather-habitat-20261227.html) · Biological sidecar and ecological modifiers · 2026-12-27 · completed

Fewer wrong hours did not reliably translate to fewer wrong days. July 2026 improved from ten wrong days to eight, yet July 2023 went from seven to nine with a two-hour delay.

## Question

Do fewer hourly temperature mistakes mean fewer wrong daily habitat categories?

## Method

Run the actual temperature rule on complete UTC dates in July and October, comparing 2026 with earlier 2023 cases. Check official forecasts on complete common dates.

## Measured

Coverage, unique dates and class support, missed and false warm days, mean-temperature RMSE and signed spread.

## Results

Fewer wrong hours did not reliably translate to fewer wrong days. July 2026 improved from ten wrong days to eight, yet July 2023 went from seven to nine with a two-hour delay.

Each group covered 39 daily predictions. No window included enough distinct warm and cool dates across both thresholds.

SSCOFS had six complete common dates in each 2026 month. Its operational product did not exist in 2023.

## Physics

The actual fall Chinook rule acts on daily average temperatures. A single thermometer measures only part of the habitat.

## Prediction

Insufficient crossings for a firm decision. Neither the temperature multiplier nor its error measures fish or catch.

## Decision

Keep the habitat model unchanged. Seek independent warm transitions and upstream heat observations.

## Limitations

Complete forecast dates end at date plus thirteen. The earlier observations also contributed to a later seasonal reference.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new Columbia weather results.
- 2026-12-27 · Results checked on 27 December UTC. Keep the habitat model unchanged. Seek independent warm transitions and upstream heat observations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/longview-weather-habitat-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/longview-weather-habitat-20261227.json)
