# Which thermal warnings survive plausible one-gauge differences?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-sensors-20261229.html) · Temperature and flow exposure · 2026-12-29 · completed

Several warm-water misses persisted after removing flagged records and allowing a margin around the temperature screen.

## Question

How many missed and false exposure days depend on borderline readings, and could a single suspect hour explain them?

## Method

Keep the full record, then isolate complete unflagged observations. Stress the temperature by 0.3°C and the discharge by 5% in either direction. Recalculate six-hour exposure counts allowing one suspect hour, score days far from the screens and compare the biggest misses by measured date and station.

## Measured

Keep all starts, failures and common supports. Require lower point RMSE and mean absolute error than the earlier temperature forecast overall and on day 14, no station more than 5% worse, no extra primary misses or false calls, and no loss at paired high or low flows. For uncertainty require equal or better mean interval and probability scores, central 80% coverage at least as close to target, and complete-day event scoring. A missing crossing or unusable measurement is not a pass. Treat repeated starts and overlapping events as dependent. No model promotion from this study alone.

## Results

At Robinson Riffle 32 forecast cases in 2024 and ten in 2026 had clean, complete daily means more than 0.3°C above the screen. Every one was missed.

After excluding days where a single changed hour could change a six-hour alert, 63 missed warm alerts remained in 2024 and 107 in 2026 at the riffle.

## Physics

A single suspect hour could explain a borderline crossing. It cannot account for all measured exposure errors in this sample.

## Prediction

The most severe failures require checking source conditions and station representativeness. These sensitivity estimates do not quantify actual thermometer accuracy.

## Decision

Preserve all observations and use separate quality and margin checks when interpreting errors.

## Limitations

Offline water exposure research at Sacramento River and Feather River thermometers using previously studied May–July records. Compare a 14-day forecast of temperature and flow with the actual conditions at the same site. No fish location, health, growth or compliance outcome is measured. Warm, cold, duration and flow thresholds describe water only. Fit the residual library on 2023. Select a candidate on 2024 and lock it before rerunning 2026. All years are known development data. No 2025 observations and no production change.

The numerical tests are isolated research only. No production change. The forecasts overlap measured dates. These exposure screens describe water conditions, not fish health or location.

## Reproduction

Use an isolated workspace and restore the earlier upstream, spawning-season and Gridley archives. Follow the offline instructions, then run python -B verify_habitat.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-sensors-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/habitat-path-sensors-20261229.json)
