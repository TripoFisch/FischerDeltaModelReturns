# What forecast weather was actually available at issue?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-weather-archive-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A stale weather bulletin could masquerade as tomorrow's weather. The corrected loader requires the forecast to extend beyond the time of issue.

## Question

Do old forecasts cover the modeled days and does the loader identify them correctly?

## Method

Check retrieval and issue times at the configured forecast grid point. Give the loader a stale forecast and a partial one.

## Measured

Count eligible post-issue data and inspect the transition to held weather.

## Results

In both private archives there were 804 future weather values at the central grid point for November 19. All 804 had later issue times. None could legitimately be used for this replay. None were available for the other five starts.

When actual measurements stopped one hour before issue, bulletins ending 15 minutes before issue or exactly at issue were incorrectly repeated through the forecast. In the controlled example constant measurements of 16 °C produced artificial excursions up to 18.53 or 19.38 °C.

Both expired cases now match the no-forecast control at 16 °C. The tests preserved the exact results of bulletins with one and 24 future quarter hours. All 133 checks covering this loader and adjacent forecast and transport routines passed.

## Physics

Forecast coverage is defined relative to the requested start time. Filling the gap from a late thermometer does not supply weather for a later day.

## Prediction

This fixes an input selection error. No eligible historical weather forecasts survived for the six starts, so these checks do not establish forecast accuracy.

## Decision

Retain the stale-forecast correction on the research branch. Keep the no-forecast development results separate from issued forecasts.

## Limitations

The check concerns one weather grid point. It cannot reconstruct an overwritten forecast or establish how often this happened in operation.

## Reproduction

Run archive.py with the frozen gauges database and the separate reference database as its two arguments. The earlier result uses 50d2055c1. The later result includes the corrected loader. Compare the probe labels and complete one-day tails and run python -m pytest python/tests/test_delta_quality_paths.py.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Retain the stale-forecast correction on the research branch. Keep the no-forecast development results separate from issued forecasts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-weather-archive-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-weather-archive-20261230.json)
