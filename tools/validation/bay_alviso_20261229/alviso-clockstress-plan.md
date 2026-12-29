# Do meter clocks or gaps decide the temperature comparison?

Which temperature and conductance results survive stricter launch clocks, instrument filters and held-out selection?

## Design

Use every plan for this station set unchanged. The primary bins align ±90 seconds to the 15 minute grid. Fit and score actual UTC seconds separately, then widen to ±450 seconds. Also displace the projected cycle and weather by ±15 minutes, never using observations from the issue as training. Clamp a displaced weather response at the final or initial supported time. For a late-report test, remove the last three nominal readings before fitting, retaining the one-hour maximum age. Test the two quality masks separately.

To avoid using a future observation in a launch, exclude any training observation with recorded time at or after the issue. Require actual scoring timestamps to lie within the 14-day half-open target. A clock shift is a diagnostic on the forecast only, never a reassignment of a reported time. At each site count support before and after every rule. Reject a full comparison on partial issue sets. Require at least 80% of the preceding 24 hours to support a day-based control.

Use matched RMSE on all pooled 15-minute observations, site and issue RMSE and days 8–14. Also report upper observed decile errors, 24°C degree-hours, and forecast warming and cooling bias where modeled air anomaly is signed. Compare only on equal masks. Hold out all 2017 field strengths until committing 2016 choices. Freeze the lowest eligible development RMSE, keep the lowest ineligible method only as a labeled exploratory contrast if none pass. No reselection on later data.

## Evidence and decision

A missing full test leaves that robustness question unanswered. Loss to either primary control or failure of the pooled criterion under a supported stress counts against robustness. Do not transfer any result to operation.

## Calendar and protection

Sturgeon 2.1.3 on the designated local Proxmox guest, one CPU and 3 GiB. Use only the archived 2016–17 Alviso stations and at most eight bounded HTTPS GRIB files from the public NOAA GEFSv12 retrospective bucket, capped at 260 MB total. Separate offline numerical analysis from public retrieval. No further USGS requests, 2025, C97, protected dates, current operational data, publication or deployment.

## Limits

Clocks here describe reading times. No archival timestamp establishes what USGS had published when the model would have run.
