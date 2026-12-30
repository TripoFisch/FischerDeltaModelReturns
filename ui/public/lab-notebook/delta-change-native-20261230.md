# Does predicting the change help at every quarter hour?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-change-native-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Forecasting the change from a recent daily cycle reduced average error by 27% against holding across 50,345 matched thermometer readings. It lost on the first day and made a Rio Vista problem worse.

## Question

Can the improvement in daily temperatures survive the return to individual thermometer readings?

## Method

Apply a measured tidal-day mean to the predicted change. Compare an alternate time window and a water calculation with paired temperature updates withheld.

## Measured

Matched quarter-hour errors per site, period and lead group, plus persistence and deletion checks.

## Results

Across seven starts the equal-site and equal-start root mean square error was 0.616 °C for the change method, 0.772 °C for travel and weather alone, 0.847 °C for holding and 1.015 °C for fallback. Pooling readings instead gave 0.683, 0.884, 0.932 and 1.120 °C respectively.

The change method beat holding on five dates and travel and weather on six. Its smallest advantage with any date omitted was 0.076 °C over holding and 0.129 °C over travel and weather. It lost to holding on August 19 and September 18 and to travel and weather on November 19.

Day one error rose to 0.348 °C against 0.259 °C held. Days two to seven scored 0.491 versus 0.723 °C, week two 0.695 versus 0.965 °C and the incomplete last day 0.731 versus 1.077 °C.

Rio Vista error rose 22.8% against travel and weather. On September 18 the correction scored 0.689 °C there against 0.523 °C for travel and weather, 0.666 °C held and 0.221 °C for fallback.

Excluding paired thermometers from the water calculation while still anchoring locally scored 0.749 °C. Changing the cycle from 25 to 24 hours scored 0.614 °C and still lost on day one.

## Physics

The gain survives a return to the native clock and a one-hour change in cycle length. This modifies the reference level at a gauge. It supplies no physical mechanism for changing the heat in an ungauged channel.

## Prediction

A strong average gain hides two failures against the predeclared five percent limits. Day one was 34.5% worse than holding and mean Rio Vista error exceeded the travel control.

## Decision

Keep the change method in research. Investigate a transition from the latest observation to a forecast change and verify spatial weather independently.

## Limitations

Seven historical development starts, six thermometers and incomplete final days. Later retrievals and reconstructed water flows prevent an issued forecast claim. No reserved verification dates were used.

Daily results were known before this native-clock check, which reuses the same seven periods. Gauge history is required even when local updates to the simulated water are excluded.

## Reproduction

Use the linked replay guide and the frozen input digests. The five consistency tests use synthetic inputs and aggregate tables. Full reproduction requires the reference archive.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the change method in research. Investigate a transition from the latest observation to a forecast change and verify spatial weather independently.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-change-native-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-change-native-20261230.json)
