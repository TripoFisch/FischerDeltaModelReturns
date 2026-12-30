# Can thermal responsiveness distinguish which neighbor changes to borrow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-response-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Similarity of recent daily temperature changes did not reliably identify which forecasts to borrow.

## Question

Can pre-issue water response amplitudes identify how much of a shared forecast a station can absorb?

## Method

The same heat input changes the temperature of a shallow reach more than a deep one. Recent daily-change amplitudes are an imperfect proxy for effective depth and advective diversity. This trial tests whether accounting for different responses protects river stations.

## Measured

The registered 2024 plan supersedes the generic seven-start description. Replay 142 historical daily issues from July 1 to November 19 at 08 UTC, using six interior and six river stations. Root mean square error here uses daily means of matched hourly CDEC temperatures in degrees Celsius. Days require at least 18 common hours.

There were 11,104 eligible interior forecast days and 11,367 river forecast days across the launches. On day 14 there were 790 and 813 respectively. Each forecast is paired against the same observed hours, the earlier seasonal confidence estimate and holding the last reading.

## Results

Registered before comparing these estimates.

The response scaled by prior co-movement raised interior error from 1.00723°C to 1.00868°C. For rivers it rose from 1.07411°C to 1.08125°C. Holding scored 1.28206°C and 1.45518°C respectively.

Similarity weighting alone gave 1.00639°C inside and 1.07474°C in the rivers. Scaling by relative change magnitude gave 1.00627°C and 1.07884°C. None passed the checks across sites or months.

Removing BDL from scoring left the interior response calculation 0.01028°C worse than the earlier forecast.

## Physics

Correlated changes over the preceding week may reflect common forcing that is already in the local estimate. The results do not support interpreting that correlation as a reliable shared heat response.

## Prediction

None of the three alternatives passed the registered tests. River error increased for every variant.

## Decision

Reject response scaling from recent thermometer agreement for general use.

## Limitations

The 2024 year was previously open for the earlier seasonal method. It is a separate historical check of the sharing rule. It does not test the 2026 hydrodynamic model in 2024. The later alternatives reuse this period.

Overlapping forecasts are correlated. The 14-day spacing check reduces overlap. Observation timestamps are available, but timely publication, revisions and sensor calibration uncertainty are unresolved. No comparable same-issue competitor was available.

## Reproduction

Use the 2024 commands in the reproduction guide from the repository root. Run python -I tools/validation/heat216_margin_20261230/audit.py to check the existing scores against prior station groups and all 14 lead days.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:33:26.747460+00:00.
- 2026-12-30 · Reject response scaling from recent thermometer agreement for general use. Registered calendar applied in place of generic fields. Recorded at 2026-12-30T15:39:02.780267+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-response-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-response-20261230.json)
