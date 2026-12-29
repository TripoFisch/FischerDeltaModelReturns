# Do meter clocks or gaps decide the temperature comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-clockstress-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Shifting a thermal forecast by a quarter hour or losing the latest three inputs left the local improvement intact. The conductance conclusion was much more sensitive to the last reading.

## Question

Which temperature and conductance results survive stricter launch clocks, instrument filters and held-out selection?

## Method

Use every plan for this station set unchanged. The primary bins align ±90 seconds to the 15 minute grid. Fit and score actual UTC seconds separately, then widen to ±450 seconds. Also displace the projected cycle and weather by ±15 minutes, never using observations from the issue as training. Clamp a displaced weather response at the final or initial supported time. For a late-report test, remove the last three nominal readings before fitting, retaining the one-hour maximum age. Test the two quality masks separately.

To avoid using a future observation in a launch, exclude any training observation with recorded time at or after the issue. Require actual scoring timestamps to lie within the 14-day half-open target. A clock shift is a diagnostic on the forecast only, never a reassignment of a reported time. At each site count support before and after every rule. Reject a full comparison on partial issue sets. Require at least 80% of the preceding 24 hours to support a day-based control.

Use matched RMSE on all pooled 15-minute observations, site and issue RMSE and days 8–14. Also report upper observed decile errors, 24°C degree-hours, and forecast warming and cooling bias where modeled air anomaly is signed. Compare only on equal masks. Hold out all 2017 field strengths until committing 2016 choices. Freeze the lowest eligible development RMSE, keep the lowest ineligible method only as a labeled exploratory contrast if none pass. No reselection on later data.

## Measured

A missing full test leaves that robustness question unanswered. Loss to either primary control or failure of the pooled criterion under a supported stress counts against robustness. Do not transfer any result to operation.

## Results

For temperature, actual sample times and the wider bin rule both gave 0.848483°C for the local fit. Shifting its clock a quarter hour earlier or later gave 0.848 and 0.852°C.

Removing the last three observations changed temperature RMSE to 0.849°C versus 1.491°C for the last available reading. The gain over the preceding day’s mean remained 18.6%. Inclusive flags and spike removal did not change the primary temperature result.

In the sole feeder conductance case, that delayed cutoff reversed the ordering between the direct mixed fit and holding last. The two flagged target jumps did not explain the large miss.

## Physics

The time support is adequate for testing local cycles. The data cannot verify what had reached a live system by a particular minute.

## Prediction

The temperature comparison survives the tested clocks and reporting delays. Conductance has too little late support and depends on the starting value.

## Decision

Carry the thermometer method into a different season with the same clocks. Preserve the reversals for the conductance test.

## Limitations

Clocks here describe reading times. No archival timestamp establishes what USGS had published when the model would have run.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry the thermometer method into a different season with the same clocks. Preserve the reversals for the conductance test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-clockstress-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-clockstress-20261229.json)
