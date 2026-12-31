# Which elevation does the Ryer Ferry gauge report?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ryer-stage-reference-20261231.html) · Forecast scoring · 2026-12-31 · completed

The 2026 Cache Slough readings are identifiable. Reclamation reported river stage to California after the federal series ended. The gauge zero is still unverified, so the large vertical difference cannot be called a water-depth error.

## Question

Can the Ryer Ferry water-level record be put on the same vertical reference as the hydraulic model for all six earlier launches?

## Method

Match the six original request hashes to the Ryer Ferry instrument audit. Check sensor, units, station location, quarter-hour supports and shared samples for both models. Use only existing comparisons.

Compare USGS station and series metadata, California's station page, Reclamation handover reports and DWR modeling records. Require an independently documented adjustment for the station, model reference and dates before any elevation calculation.

## Measured

Station identity, original event receipt hashes, historical and current operators, clock and unit conventions, supported quarter-hours and independently verified vertical adjustments.

## Results

USGS 11455385 ended its gage-height series on 1 October 2025. California reports transfer of flow and water quality to Reclamation on 1 December 2025. Reclamation's 12 June 2026 status report independently confirms RYF stage and velocity on CDEC before these launches.

All six original requests used California event sensor 1 for stage in feet. The exchange is listed as FLOWWEST. Flow sensor 20 and velocity sensor 21 supplied the other fields in the original support check. The two models share 8,032 of 8,048 possible quarter-hours.

The old USGS location record reports 2 feet on NAVD88 with 4.3 feet of altitude accuracy from a terrain model. Those values concern site altitude. They establish neither the water-level sensor's zero nor the accuracy of the readings.

A DWR comparison table labels the 2018 to 2023 USGS elevations as NAVD88. It does not cover the new instrument record. No station-specific adjustment for these six launches met the evidence requirement.

## Physics

A water-level sensor can follow the rise and fall of the tide accurately while using a different zero from the hydraulic model. A constant offset cancels from the centered error. A mid-run reset would require dated corrections.

## Prediction

The source is consistent with the 2026 monitoring network. The earlier unadjusted discrepancy remains unresolved. The records do not establish a gauge fault or explain the error in flow timing.

## Decision

Withhold absolute elevation comparisons at Ryer Ferry. Keep the measured series and the earlier tidal-shape results. Obtain the operator's reference marks, effective gauge zero and exchange adjustments, and confirm the specific model elevation reference before rescoring.

## Limitations

The original event records were checked through earlier audit hashes and matched counts. No readings were downloaded. The public station pages do not supply a complete instrument maintenance or correction history.

Reclamation describes replacement flow and sediment ratings as provisional pending validation. This caution does not establish a fault in stage.

## Reproduction

Run trace_ryer.py in the study directory. See reproduction.md for the source integrity checks and evidence.md for operator records and vertical reference evidence.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Withhold absolute elevation comparisons at Ryer Ferry. Keep the measured series and the earlier tidal-shape results. Obtain the operator's reference marks, effective gauge zero and exchange adjustments, and confirm the specific model elevation reference before rescoring.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ryer-stage-reference-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ryer-stage-reference-20261231.json)
