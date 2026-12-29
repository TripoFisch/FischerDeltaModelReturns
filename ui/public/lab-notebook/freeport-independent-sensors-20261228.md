# Did both banks at Freeport cool by fifteen degrees?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-independent-sensors-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Two other Freeport series did not show the sharp cooling.

## Question

A constant low value extends from before the July 15 issue into verification. Is it present in another public measurement channel?

## Method

Retrieve only public USGS water temperature at station 11447650 for July 13–17, 2026 UTC. Keep each individual monitoring series, provisional status, flags and times separate. Compare common timestamps with CDEC FPT and the two inputs LIS and VER and downstream RVB. Include differences on the 17 low hours and all other common hours. Do not assume independence of CDEC and the USGS pump stand. No model input from this retrieval.

## Measured

Distinguish full support from daily summaries and partial records. Require simultaneous coverage and measurement metadata to attribute the event. Leave any unresolved source in the existing score and keep all new observations diagnostic.

## Results

At the 17 common hours the USGS East Fender record stayed between 21.3 and 21.6°C. The Right Bank Pump stayed between 21.3 and 21.5°C.

The former record was approved and the latter provisional. Outside that interval the short comparison showed mean absolute differences of only 0.012°C and 0.042°C.

## Physics

The two USGS records contradict widespread cooling. Possible common telemetry or data paths mean we cannot assume independence.

## Prediction

The comparison tests the observation stream without evaluating forecast skill.

## Decision

Use the event to challenge forecast initialization. Do not erase observations or attribute a device failure.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Use the event to challenge forecast initialization. Do not erase observations or attribute a device failure.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-independent-sensors-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-independent-sensors-20261228.json)
