# Can the incoming-wave method improve the two actual Delta flow fallbacks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-inlets-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

Against the existing no-agency fallback the stable step helped Vernalis in both windows. At Freeport its clear first-day gain disappeared over two weeks.

## Question

When the agency forecast is missing, do the same multi-path rules improve over holding Vernalis flow and the last usable tidal mean at Freeport?

## Method

Use the seven open starts and frozen in-memory discharge histories, with River Forecast Center substitution disabled for both inlet controls. Compare flows at Vernalis and measured complete 25-hour means at Freeport.

Compare fixed paths, the trailing-history mixture and the same mixture with stable upstream steps. Preserve the current fallback when a candidate lacks support.

## Measured

Score exact target quarters, first day and all available days to fourteen, full-day lead slices, volume closure, six input ages, and paired target uncertainty.

## Results

All seven Vernalis starts improved on day one, with five improved overall. Fixed path fractions improved Freeport on all seven first-day center tests and six full periods.

Available support on day one was 168 hours across all seven Vernalis starts and only 80.5 hours of fully observed centers at Freeport.

For input ages of 6, 12 and 24 hours every candidate needed the prior fallback on November 19 at Freeport.

## Physics

The existing Freeport input holds the last usable tidal mean. The measured target reference required 100 consecutive observed quarters fully after issuance. The filtered signal and physical water were accounted for separately.

## Prediction

Vernalis stable-step RMSE fell from 4.452 to 1.925 cubic metres per second on the first day and 11.330 to 10.943 overall. Freeport fell from 43.231 to 24.755 on available first-day centers but rose from 65.544 to 65.613 overall.

## Decision

Retain the actual fallback. Investigate quarter-hour target variability and whether the dated Freeport history can support a complete earlier tidal reference.

## Limitations

Fallback is a conditional scenario. Neither the historical agency issue nor a live forecast score is available. A 25-hour mean requires both sides of a tidal cycle and cannot represent instantaneous signed transport.

The comparison excludes agency forecasts by design. Measurements were retrieved later and do not prove real-time availability.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:27 UTC.
- 2026-12-30 · Closed at 18:29 UTC. Retain the actual fallback. Investigate quarter-hour target variability and whether the dated Freeport history can support a complete earlier tidal reference.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-inlets-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-inlets-20261230.json)
