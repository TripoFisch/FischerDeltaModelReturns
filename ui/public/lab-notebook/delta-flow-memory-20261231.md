# Can a change in freshwater supply explain the later salt errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flow-memory-20261231.html) · Forecast verification · 2026-12-31 · completed

At Georgiana Slough, keeping the changing tide but removing the predicted slow salt movement helped more than estimating dilution from local flow. Upstream on the Sacramento, the observed flow relationship helped on day 14 but failed on later starts.

## Question

Does the discharge forecast at a conductivity gauge contain useful information about the next fortnight of salt levels?

## Method

Use the earlier sealed delta-drift-context file, the December 31 00 UTC archive and only the discharge forecast published by Sturgeon alongside each conductivity series. Require the same nominal launch, publication, station and target clock. Use sites with both measurements, including Georgiana Slough, the Sacramento River above the Delta Cross Channel, and the Cross Channel itself. Leave every other station unaltered. Do not transfer flows from other gauges. No later reading, updated river model or alternate forecast enters a prediction.

Use consecutive 25-hour blocks of observed discharge and conductivity from the earlier of the two latest available readings, covering up to 30 days. Require at least 20 well distributed hourly bins of each series. Require at least eight complete blocks, a nonzero consistent discharge direction in the records and a matching direction in the issued mean. Drop blocks where net flow is less than half the mean absolute flow. Check this condition again on the published forecast. The gate channel is a useful check for unsupported low or reversing flows.

Use a 25-hour time integral of piecewise linear forecast values on the issued clock, centering it except at the ends. The issued series has six-hour spacing at long leads and cannot resolve fine tidal changes. Test the change in the slowly varying concentration relative to its first 25 hours, retaining the shape of the lasting estimate. Preserve day one after publication, then introduce the replacement gradually over 25 hours. As a control remove the slow movement without adding any new signal. For dilution use a constant excess load above the lower decile of historical block means. For empirical response use the median pairwise slope of conductivity against log flow on earlier blocks, and separately test a 25-hour lag. Limit slopes to changes spanning at least the interquartile range of historical log flow, require a minimum of eight such pairs and bound predicted concentration changes by the observed block range. Exclude low or reversed periods and retain the original when unsupported. These are estimates at a station and do not impose mass changes on the network.

Freeze all alternatives before scoring. Reproduce all 350 station by day cells and 56,418 salt comparisons. Include unsupported records at issued values as in delta-drift-context. Report all station RMSE and pooled absolute errors, also compare with holding only where available. Require unchanged first days and no change to other stations. At both Georgiana and Sacramento require reduced RMSE versus lasting, issued Sturgeon and DSM2 on the full and day 14 panels and versus lasting on days 8–14. Require improvement over the flat control on day 14. Do not accept larger full-window or day 14 median or pooled absolute error overall, or any larger station RMSE at the Cross Channel or the later three-day panel. Check isolated gains against the contribution of the December 15–17 period. These dates have already guided development and cannot justify a default change.

## Measured

Co-located discharge and salt history support, sign and reversals, model discharge range, concentration change, station and network errors and sensitivity to December 15–17.

## Results

All 56,418 full-period comparisons reproduced, with day one unchanged. Of 105 station starts with paired quantities, 99 had the earlier salt estimate and 66 qualified for flow adjustment. The Cross Channel stayed unchanged. Three synthetic checks passed.

At Georgiana, removing slow drift cut day 14 conductivity RMSE from 14.76 to 12.52 µS/cm, below DSM2 at 14.26. A fitted local flow response raised that error to 15.24. Removing December 15–17 still favored the flat control, 12.40 versus 14.48 for the dilution formula.

At the Sacramento station, the fitted simultaneous response cut day 14 error from 14.96 to 12.65 µS/cm, below the flat control at 13.24 and DSM2 at 14.34. The same estimate increased three-day error on later starts from 7.75 to 9.10.

All four alternatives increased error at both primary stations in the later three-day sample. No general rule passed.

## Physics

Discharge through a side channel can change with the allocation of flow at a fork. Its concentration need not vary inversely with that local discharge. Upstream water composition and how long it remains in the reach may matter more.

## Prediction

The simultaneous flow response was useful at the main river on older starts but failed to transfer to the side channel or later starts.

## Decision

Reject replacement by local discharge alone. Test how long upstream concentration changes persist and whether main-channel information transfers to a side branch. Keep published values unchanged.

## Limitations

Conductivity is an indicator of dissolved salts, not a conserved concentration. A constant excess load is only a control hypothesis.

Shared measurements, changing releases and prior exploration reduce independence. Flow and salt may change for different reasons, including weather, gate operation or upstream travel time.

## Reproduction

Verify the original forecasts, pre-issue histories and paired discharge on the frozen store. Generate the receipt separately from scoring as shown in README.md.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Reject replacement by local discharge alone. Test how long upstream concentration changes persist and whether main-channel information transfers to a side branch. Keep published values unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flow-memory-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flow-memory-20261231.json)
