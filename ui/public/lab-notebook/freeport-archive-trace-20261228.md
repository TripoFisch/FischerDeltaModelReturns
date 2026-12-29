# Where did the seventeen-hour plateau enter the record?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-archive-trace-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The repeated low value was already in the source archive.

## Question

Can the archived Freeport values be traced to CDEC, a downstream conversion, or a later revision?

## Method

Check sensor 25 event values and flags for July 13 to 17 only. Verify clock convention and unit conversions against original code and matching times in the locked local archive. Compare the CDEC series with both USGS temperature channels before, during and after the event. Keep the measured record intact. Distinguish current revised values from information available when the forecast was made.

## Measured

Require raw provenance to name the source of the anomaly. Archive labels alone cannot establish hardware failure. If the API is unavailable, report the remaining gap.

## Results

The July CDEC response reproduced the archived 43.5°F values at all 17 common times. Conversion gives 6.39°C.

No data flag in this block identified the jump. The comparison spans July 14 at 21 UTC through July 15 at 13 UTC inclusive.

## Physics

The discrepancy predates the Sturgeon unit conversion. The source of the discrepancy remains unresolved.

## Prediction

Storing the source response makes the replay auditable.

## Decision

Preserve the response, timestamp comparison and both USGS series.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Preserve the response, timestamp comparison and both USGS series.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-archive-trace-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-archive-trace-20261228.json)
