# Did we overlook the river temperatures on the Bay–Delta map?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shared-bay-river-ledger-20261227.html) · Forecast verification · 2026-12-27 · completed

The shared ledger adds 33 full two-week checks. The previous Delta results are unchanged.

## Question

Which published non-Delta fields are shared by both map variants and how accurately did they predict measurements?

## Method

Audit the shared forecast ledger separately from both Delta solvers. Preserve the previous comparisons.

## Measured

Prediction error in real units against field readings by day, gauge and original publication.

## Results

The shared ledger adds 33 full two-week checks. The previous Delta results are unchanged.

On 15 upstream flow gauges, typical error rose from 1.53 to 6.99 m³/s. On four river temperature gauges it rose from 0.31 to 1.05 °C. Only one beat holding steady on day 14.

On 12 Bay temperature gauges, typical error rose from 0.38 to 1.27 °C. At the two Bay salinity gauges it rose from 1.25 to 1.58 PSU.

On its own matching sample, the Bay adjustment beat the original NOAA input at 10 of 12 temperature gauges and both salinity gauges on days 1 and 2. No native comparison is available after that.

## Physics

The publication stores only the replacement channels with the Delta solver. Rivers, Bay and coast are common to both versions.

## Prediction

The comparison with the Bay input measures the effect of our adjustments to NOAA. The original Delta branch was excluded.

## Decision

Include shared water forecasts on the regional and public report cards, separately from Delta results.

## Limitations

Only matching published reach records qualify. 7,006 prospective rows lacked confirmed shared support or a unique match. The offshore buoy lacks a complete run.

Starts overlap and span earlier code versions. Source comparisons use every matching issue in the native period, separately from the full two-week set.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Raw histories stay with their custodians.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new cross-region results.
- 2026-12-27 · Results checked on 27 December UTC. Include shared water forecasts on the regional and public report cards, separately from Delta results.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shared-bay-river-ledger-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shared-bay-river-ledger-20261227.json)
