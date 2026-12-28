# How far ahead can we check a forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/issued-horizons-20261227.html) · Forecast verification · 2026-12-27 · completed

All nine regions have some post-publication measurements. Five have measured series through day 14.

## Question

How close were issued forecasts to measurements on each of the first 14 days and how many days can we compare fairly with DSM2?

## Method

Use verified publication, matched targets, distinct observations and equal station weights within each quantity. Keep replays and the prior-reading control separate.

## Measured

Daily root mean square errors by region and quantity, issue dates and station coverage. Match competitors on the same samples.

## Results

All nine regions have some post-publication measurements. Five have measured series through day 14.

The eligible observations produced 1,589 station, day and comparison rows. Four regions only had short tidal matches. Rainfall-derived discharge in Venice and the Bosporus was excluded. The independent extraction reproduced exactly the same measurement-only file.

On all eligible issues the Delta had paired DSM2 results through the fourteenth day for six flow, two salinity and 23 conductivity records. The five-day limit belonged to a separate set of historical salt replays.

## Physics

No change to physics.

## Prediction

The archive measures completed predictions. Its changing support means day-to-day differences here need not reflect forecast degradation alone.

## Decision

Publish elapsed day and support counts. Keep short checks and complete two-week runs distinct.

## Limitations

Published versions may differ from the current model.

Errors mix the versions people actually received. There are no inferred zero errors or wins from a missing rival.

## Reproduction

Run python -I tools/validation/forecast_horizons/report.py --check in the model repository. The attached instructions describe the separate read-only extraction. It depends on the operational observations and forecasts at this cutoff.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Scope and metrics fixed before extracting daily scores from the nine forecast archives.
- 2026-12-27 · Verification completed on 27 December 2026 UTC. Publish elapsed day and support counts. Keep short checks and complete two-week runs distinct.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/issued-horizons-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/issued-horizons-20261227.json)
