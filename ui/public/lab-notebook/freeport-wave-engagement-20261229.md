# Can coherence determine whether to add tidal motion to a river reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-wave-engagement-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Prior agreement did not reliably distinguish when the tidal correction should be used.

## Question

A strong Freeport response and nearly absent Verona response suggest a physical switch between tidal and fluvial channels.

## Method

Use only the same as-issued launches. Fit two nonoverlapping prior 14-day harmonic series and project the older coefficients onto the more recent dates. Enable the 21-day four-frequency addition only when the older fit improves prelaunch residual prediction. Compare a continuous attenuation using the out-of-sample residual variance accounted for, and an elapsed 7-day exponential. Check early and late time bands and hold all periods and cutoffs fixed.

## Measured

For point discharge compare RMSE, direction and mean bias at native leads and each day through day 14 with the same observed time and site, and also the 25-hour mean. Require lower paired mean and median, no more than 5% weekly degradation on any start, weekly improvement, stable sign at a 15-minute clock shift and source/input supports. Report the native direct product only on its own horizon. A conditional signal is eligible only as an experimental gauge forecast.

## Results

At Freeport the switch using two prior intervals reached 66.95 versus 96.51 m³/s on 14 alternate issues, including 49.92 in week one and 78.77 in week two. Using flow scaling directly reached 66.56.

The analogous Verona test had sufficient support for nine starts. Its whole mean changed from 43.19 to 43.13 m³/s, with a first-week regression exceeding 5%. Late errors were nearly unchanged.

## Physics

A weak but repeatable component can activate the switch without adding enough useful information to offset errors in the background.

## Prediction

A local benefit did not make the switch broadly safe. Missing prior data limits support.

## Decision

Reject automatic activation across stations. Examine independent discharge records.

## Limitations

2026 April to November on USGS Freeport and Verona. The 13 earlier starts are development, the following 14 forecast files have different dates with overlapping verification, so they are a sensitivity to launch, never independent seasons. Historical measurement timestamps and later snapshots cannot prove ingestion time. Six hours of weather-product publication allowance. Do not cross any reserved periods. Preserve the original hydrodynamic flows and model calibration.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-wave-engagement-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-wave-engagement-20261229.json)
