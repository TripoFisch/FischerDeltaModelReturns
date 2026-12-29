# Can we resolve the tidal swing without knowing a full extra day of the storm?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-as-issued-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The Freeport point-flow gain persisted with a shorter publication allowance and earlier meter cutoff.

## Question

The original 24-hour launch delay is unlike an operational handoff. How does the signal perform six hours after the file time?

## Method

Preserve the previous 13 development products. Lock another file schedule May 1 every 15 days through November 15, 2026 at 12 UTC. Simulate publication at 18 UTC that day only with an earlier or equal source timestamp. Derive the prior tidal residual solely from measurements ending at product reference time, and separately at launch time. Compare the unfiltered CNRFC forecast, the runner filter with a 24-hour offset taper and the tidal alternatives through the common native horizon and out to 14 days, with explicit endpoint hold. Gauge data only as observed by timestamp. Raw vendor and runner outputs have different assimilation cutoffs.

## Measured

For point discharge compare RMSE, direction and mean bias at native leads and each day through day 14 with the same observed time and site, and also the 25-hour mean. Require lower paired mean and median, no more than 5% weekly degradation on any start, weekly improvement, stable sign at a 15-minute clock shift and source/input supports. Report the native direct product only on its own horizon. A conditional signal is eligible only as an experimental gauge forecast.

## Results

For 14 alternate starts, the 234 shared hours gave 91.31 m³/s for the direct NOAA input and 92.36 for the smoothed reconstruction. Restoring a tide using meter history only through the source reference time gave 60.97. The tidal variant was closer in all 14 comparisons.

With the last NOAA value held after its horizon, the smoothed 14-day result changed from 97.01 to 67.28 m³/s. Weeks one and two moved from 86.50 and 104.91 to 50.78 and 78.79. Day 14 dropped from 106.48 to 74.72. With six additional hours of readings and flow scaling, 14-day error fell from 96.51 to 66.56.

At Verona the issue-time tide changed the whole score by only 0.05 m³/s on 12 launches. One first week was more than 5% worse.

## Physics

The signal depends on the quantity and place being predicted. A prior tidal residual appears repeatable at Freeport across launch conventions.

## Prediction

These hindcasts use NOAA as the river input. This is an added local observation estimate with shared information. The overlapping launches do not prove independent forecast skill.

## Decision

Retain the Freeport-only point calculation for a separate-year test. No change in river forcing.

## Limitations

2026 April to November on USGS Freeport and Verona. The 13 earlier starts are development, the following 14 forecast files have different dates with overlapping verification, so they are a sensitivity to launch, never independent seasons. Historical measurement timestamps and later snapshots cannot prove ingestion time. Six hours of weather-product publication allowance. Do not cross any reserved periods. Preserve the original hydrodynamic flows and model calibration.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-as-issued-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-as-issued-20261229.json)
