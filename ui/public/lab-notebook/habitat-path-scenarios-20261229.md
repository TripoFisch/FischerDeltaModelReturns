# Can preserving the weather and operating sequence narrow temperature uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-scenarios-20261229.html) · Temperature and flow exposure · 2026-12-29 · completed

Perturbing the forecast timing improved average interval loss slightly but missed almost half the final-day readings in 2026.

## Question

Does keeping the paired flow and temperature errors of each past fortnight improve probability and coverage forecasts?

## Method

Use only the completed 2023 temperature and flow residual trajectories, pairing by original issue and lead. Compare unchanged paths, centering, sign reflection, recent-condition weighting and timing perturbations with independently paired discharge. Report interval score, empirical coverage, width, CRPS, 50% alerts and event Brier score, including day 14.

## Measured

Keep all starts, failures and common supports. Require lower point RMSE and mean absolute error than the earlier temperature forecast overall and on day 14, no station more than 5% worse, no extra primary misses or false calls, and no loss at paired high or low flows. For uncertainty require equal or better mean interval and probability scores, central 80% coverage at least as close to target, and complete-day event scoring. A missing crossing or unusable measurement is not a pass. Treat repeated starts and overlapping events as dependent. No model promotion from this study alone.

## Results

On 2026 day 14 the selected central 80% range covered 52.6% versus 52.9% for the previous range. Centering past errors reached 72.0% and reflecting reached 95.4% with greater width.

Centering reduced day 14 interval loss from 4.14 to 2.40°C in 2026 but raised it from 2.64 to 2.96°C in 2024. Shuffling temperature and discharge pairings did not change temperature marginals.

## Physics

A single summer of historical forecast errors does not encompass the variability of managed releases across years.

## Prediction

The range methods moved coverage, precision and event probabilities in different directions.

## Decision

Retain full trajectory comparisons and reject operational use of the proposed ranges.

## Limitations

Offline water exposure research at Sacramento River and Feather River thermometers using previously studied May–July records. Compare a 14-day forecast of temperature and flow with the actual conditions at the same site. No fish location, health, growth or compliance outcome is measured. Warm, cold, duration and flow thresholds describe water only. Fit the residual library on 2023. Select a candidate on 2024 and lock it before rerunning 2026. All years are known development data. No 2025 observations and no production change.

The numerical tests are isolated research only. No production change. The forecasts overlap measured dates. These exposure screens describe water conditions, not fish health or location.

## Reproduction

Use an isolated workspace and restore the earlier upstream, spawning-season and Gridley archives. Follow the offline instructions, then run python -B verify_habitat.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-scenarios-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/habitat-path-scenarios-20261229.json)
