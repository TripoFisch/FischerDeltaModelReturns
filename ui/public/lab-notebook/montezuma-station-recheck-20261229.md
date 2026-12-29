# Do the gate comparisons change on the verified gauge clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-station-recheck-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The corrected station clock cuts the apparent flow error substantially. The logged gate mode helps more than the old test indicated, yet fails the wider salt checks.

## Question

The summer CSV observation labels differed from JSON by an hour. Which apparent stage or flow gains survive comparison to the right observation times?

## Method

Repeat the station-only comparisons on common UTC instants using verified JSON timestamps. Recheck sign tests and both clock assumptions for the separate gate workbook. Preserve original results and leave all solver and EC times intact.

## Measured

Use the same quality thresholds and report changed support, gate flow, stage and monitor comparisons. Include both active and open dates and every previous veto.

## Results

Holding model water fixed, the mean National Steel flow RMSE across six starts fell from 100.89 to 78.52 m³/s after clock verification. For retrospective mode it fell from 95.16 to 68.48. All seven candidate schedules still miss at least one acceptance check.

The supervised August 2018 diversion, reported at 196 million m³, measures 192.9–193.3 million m³ in the shifted CSV sensitivity. The two 2026 gate-state contrasts give +41.8 and +27.8 m³/s against the open reference. The slope test alone remains inconclusive.

Roaring River’s de-meaned water-level RMSE on the original bank fell from 0.750 to 0.385 feet. The other bank gave 0.447 feet on the corrected clock. Neither the model clock nor the computational water was edited.

## Physics

The seasonal CSV mismatch biased tidal timing, stage and flow in the original diagnostic. The sign of marsh inflow and the broader decision survive independent checks. The operating ledger’s own clock is still ambiguous.

## Prediction

This is a correction to the historical verification record. Simulated concentration, held observations, the original model ingest and forecast inputs stayed unchanged.

## Decision

Use the corrected station clock for further water comparisons and report the original findings alongside it. Keep the operating-log interpretations separate and hold current deployment.

## Limitations

Current public observations are revised historical series. A corrected research comparator does not imply that the deployed JSON ingestion was wrong.

## Reproduction

Retrieve the exact JSON records with fetch_exact.py. Run recheck.py prepare, the original gate schedules and recheck.py replay before the sensor alternatives.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The first measurements were retained. Rechecked all seven gate schedules without rerunning model water or changing input times.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-station-recheck-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-station-recheck-20261229.json)
