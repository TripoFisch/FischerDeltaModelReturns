# Does the surface salt-front check cover a full tide at the gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-front-clock-20261231.html) · Forecast verification · 2026-12-31 · completed

At Port Chicago, 38 measurements from 10 hours qualified as a full day. The revised check requires 18 different hours at each gauge and 18 shared hours across the crossing. All 30 recent days remain supported.

## Question

Are station readings sufficiently distributed through a local day to locate the Delta salinity front?

## Method

Compare the existing observation check with equal hourly weighting and paired hourly support on both sides of the salt front.

Use only the latest thirty complete Pacific standard days in the frozen measurement snapshot.

## Measured

Hours, gauge-days, supported crossing locations and their differences in kilometres.

## Results

On 30 recent days, 30 November to 29 December 2026, each method located the surface front. Equal hourly weighting changed its position by 12 m on average and by 113 m at most.

In the earlier year ten Port Chicago days and one Emmaton day passed the count of readings but had fewer than 18 separate hours. On 19 January 2026, the original estimate was 62.38 km from the Golden Gate. Omitting the short Port Chicago record and spanning the gap gave 77.91 km. The two sides lacked the measurements to establish a crossing, so the revised check reports it as missing.

In the earlier 365 days the old method placed 329 crossings and reported 36 beyond the seaward end. Requiring contiguous stations and simultaneous samples supported 164 crossings and 16 seaward classifications. All 185 remaining days lacked adequate support. Missing earlier stations account for more exclusions than short records alone.

The runtime reader agreed with the paired method across the two windows. All 13 targeted runtime tests and three independent timing checks passed.

## Physics

The tide changes salt concentrations within a day. More samples at one tidal phase can shift a daily mean. A measurement gap can invalidate the crossing between neighboring stations.

## Prediction

This corrects the measurement used to assess a forecast. It does not establish improvement in modeled salt transport.

## Decision

Use the shared-hour check for observed surface crossings. Do not count an unsupported date in the error statistics. Keep modeled salinity, tidal filtering and the near-bed calculation unchanged.

## Limitations

This is a surface conductance proxy. Bottom salinity and fish presence are separate measurements.

One incomplete historical archive can have fewer stations than were working in the field. Neither inter-station interpolation nor a surface conductivity threshold is a direct observation of the salinity near the bed.

## Reproduction

Use the read-only station store from 31 December 2026 at the 00 UTC cutoff. Run clock_check.py STORE NEW_REPORT, then compare_implementation.py STORE. Distances are the ones used by the issued surface check.

Run the companion tests and the front clock and isohaline tests in the Python suite.

## Record history

- 2026-12-31 · Registered sample, hour and simultaneous-hour methods with the existing 18-hour requirement.
- 2026-12-31 · All six sites had at least 719 hours of coverage in the 30-day window. Registered a separate earlier year to test sensitivity to incomplete days before calculating daily outcomes.
- 2026-12-31 · Verified the shared-hour check in both windows. Accepted the correction to the observation comparison only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-front-clock-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-front-clock-20261231.json)
