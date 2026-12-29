# Can the water and forecast clocks support an exposure comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-inputs-20261229.html) · Temperature and flow exposure · 2026-12-29 · completed

Nine water thermometers supplied 9,464 forecast and measurement pairs over the two study summers.

## Question

Which actual days and thermometers have simultaneous temperature and discharge, including at high flow?

## Method

Check all earlier temperature, hourly and flow predictions against the previous file digests and available raw hourly CDEC values. Require the exact historical issue and observed day alignment. Preserve flags and gaps, refuse mismatched measurements and verify that the evaluator cannot send targets back to the forecaster.

## Measured

Keep flags and exclusions by site and year. Require exact agreement with archive hashes and the allowed startup clocks. Never classify an absent observation as exposure-free.

## Results

The hourly and daily targets matched the previous CDEC arrays and quality masks. Each launch had a complete set of the three daily weather samples used by the earlier reference.

Gridley retained 65 distinct temperature dates in 2024 and 55 in 2026. The June 9, 2026 joint agency check lost every day to the common mask.

## Physics

A dense series of overlapping daily launches can conceal the absence of an entire measured episode.

## Prediction

Historical source times support a reconstructed comparison, with no guarantee about actual reporting delay.

## Decision

Retain time, coverage and quality guards. Preserve gaps in joint temperature and flow comparisons.

## Limitations

Offline water exposure research at Sacramento River and Feather River thermometers using previously studied May–July records. Compare a 14-day forecast of temperature and flow with the actual conditions at the same site. No fish location, health, growth or compliance outcome is measured. Warm, cold, duration and flow thresholds describe water only. Fit the residual library on 2023. Select a candidate on 2024 and lock it before rerunning 2026. All years are known development data. No 2025 observations and no production change.

The numerical tests are isolated research only. No production change. The forecasts overlap measured dates. These exposure screens describe water conditions, not fish health or location.

## Reproduction

Use an isolated workspace and restore the earlier upstream, spawning-season and Gridley archives. Follow the offline instructions, then run python -B verify_habitat.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-inputs-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/habitat-path-inputs-20261229.json)
