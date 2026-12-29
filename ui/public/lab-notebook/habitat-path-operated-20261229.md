# Can an issued Gridley flow forecast improve temperature exposure at the same place?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-operated-20261229.html) · Temperature and flow exposure · 2026-12-29 · completed

Using the issued Gridley discharge improved temperature on part of summer 2026, but holding the thermometer was better.

## Question

Would substituting actual archived agency flow guidance improve heat exposure relative to the earlier local flow prediction?

## Method

Read the issued GRIC1 ensemble, with nominal and publication clocks verified before each tested thermal issue. Use only the three matching disjoint dates per summer, compare the agency mean, the earlier local flow prediction, held flow and per-trace residence corrections. Require identical thermometer and discharge support. Exclude unavailable 2023 issuances.

## Measured

Keep all starts, failures and common supports. Require lower point RMSE and mean absolute error than the earlier temperature forecast overall and on day 14, no station more than 5% worse, no extra primary misses or false calls, and no loss at paired high or low flows. For uncertainty require equal or better mean interval and probability scores, central 80% coverage at least as close to target, and complete-day event scoring. A missing crossing or unusable measurement is not a pass. Treat repeated starts and overlapping events as dependent. No model promotion from this study alone.

## Results

On 21 supported 2026 dates, the NOAA discharge mean scored 13.45 m³/s against 45.25 locally. Its inverse-flow temperature adjustment cut error from 0.677 to 0.541°C. Holding gave 0.488°C.

Across 42 dates in 2024 the agency adjustment barely changed the temperature result, from 1.420 to 1.419°C. Discharge itself favored the local forecast by about 2.5 m³/s.

## Physics

The archived flow forecasts offer another estimate of travel time but supply no release-water temperature.

## Prediction

A missing June forecast comparison and the earlier summer result limit the gain. No issued water-temperature competitor was tested.

## Decision

Do not substitute the Gridley flow estimate as a general temperature solution.

## Limitations

Offline water exposure research at Sacramento River and Feather River thermometers using previously studied May–July records. Compare a 14-day forecast of temperature and flow with the actual conditions at the same site. No fish location, health, growth or compliance outcome is measured. Warm, cold, duration and flow thresholds describe water only. Fit the residual library on 2023. Select a candidate on 2024 and lock it before rerunning 2026. All years are known development data. No 2025 observations and no production change.

The numerical tests are isolated research only. No production change. The forecasts overlap measured dates. These exposure screens describe water conditions, not fish health or location.

## Reproduction

Use an isolated workspace and restore the earlier upstream, spawning-season and Gridley archives. Follow the offline instructions, then run python -B verify_habitat.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-operated-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/habitat-path-operated-20261229.json)
