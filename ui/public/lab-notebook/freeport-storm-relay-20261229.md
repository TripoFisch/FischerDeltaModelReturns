# Can one river gauge forecast the next after the downstream product expires?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-storm-relay-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A longer upstream forecast lowered one average slightly but lost on nine of thirteen starts.

## Question

The upper river forecast can extend well beyond the downstream one. Can its flood-wave signal replace flat extension at Freeport?

## Method

Retain all supported deterministic hours. Carry the change in the median and 10% trimmed-mean upper Wilkins Slough ensemble with 24, 48 and 72 hour lags relative to the last supported downstream hour. Compare with a blended return toward launch flow over 96 hours and a lower ensemble change until it ends. Treat lags as scenario brackets. Preserve the model’s 25-hour filter and separately test ungated ensemble flows against the same measurements. Pair forecasts only by time, never by column number.

## Measured

Check all eligible releases at 25-hour centered and raw discharge with the same complete targets. Require at least 80% of targets per lead band for comparisons, strict lower average and median paired error on days 11–14 than flat extension and last reading, no first-week degradation, no more than 5% relative loss for any case by week, improvement across seasons and at least eight independent releases before further use. Report mean and signed changes, included and missing station periods. Do not pick ensemble members after verification.

## Results

The lowest final-four-day mean among the tested bridges came from a 72-hour delay with a trimmed upper ensemble. Mean centered RMSE fell from 78.47 to 78.22 m³/s. The median paired change was 1.06 m³/s worse. Three starts lost over 5% and September 5 lost 14.55%.

Instantaneous week-two RMSE moved from 112.02 to 111.57 m³/s. The median was still 0.33 m³/s worse. On day 14 alone the centered improvement averaged only 0.025 m³/s.

At 48 hours the median bridge gave 79.00 m³/s over the final four days. Continuing the nearer lower ensemble change gave 84.40.

## Physics

A delayed anomaly from one river can miss changes in the Feather and American rivers and the bypass system.

## Prediction

The small average gain was selected among alternatives on the same data. It did not meet the transfer conditions.

## Decision

Reject routine single-tributary propagation. Preserve all delay results for comparison with a multi-input water budget.

## Limitations

Development comparison during January–November 2026 at Freeport. Use the frozen USGS 11447650 discharge snapshot, UTC measurement timestamps and the historical NOAA CNRFC archives. Launch at 12 UTC the day after each file date, using only files timestamped before launch and readings timestamped no later than launch. The archive timestamp is a proxy for publication. Exact receipt history is unavailable. No protected windows, 2025 or private holdouts. Do not change operations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-storm-relay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-storm-relay-20261229.json)
