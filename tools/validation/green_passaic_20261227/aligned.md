# Can we match the official Passaic issue and target clocks?

Registered 27 December UTC, d7311609dd183e500ced58816b25f62d5afa3014. The original
[issued comparison](matched.md) had different start times. This is a
**historical experiment at NOAA's own issue times**, separate from
Sturgeon's published series. Use only the [frozen upstream travel
rule](passaic.md) with inputs available at those starts. No calibration.
Only an independent forward trial can confirm performance.

Use the first official discharge forecast at each gauge on each UTC
day December 14–23, 2026 with six-hourly, contiguous, finite original
discharge targets in the following 72 hours. A malformed or absent first
issue means a missing day. No change to later issues. Use the precise
Iowa State archived NOAA issue times and native targets at Pine Brook and
Little Falls. Use the same whole-hour USGS reading at the same station
for every method, including the original held control, exactly on target
with no interpolation. Verification stops December 27 at 06:00 UTC.
Do not use the official downstream forecast as an input.

For each start use the latest separately captured, fully published
Sturgeon baseline snapshot **already recorded and published** at the
gauge by the NOAA issue. Verify its origin, history SHA, measurement,
write time and unit. Reject a measurement older than 12 hours or one
not provably in that file. Always anchor at the last such reading. Use
Chatham's latest forecast dated at least six hours earlier and no more
than 36 hours before the official issue. This avoids assuming access to
the simultaneous issue. Require uninterrupted support at the start.
If unavailable use only the held value and identify the fallback.
Shift from the value at that reading's time minus travel time to the
one at forecast target minus travel time. Apply the same first and last
point holds as before. Never extend the competing forecast.

Score all common targets plus the exact native targets up to the last
driver arrival. Report each by day, site, start, sample size, bias,
RMSE, start spread, median and 90th percentile absolute error in m³/s.
Separate the earlier five and later five dates. A historical pass
requires at least four starts per half at both gauges, each with at
least ten verified targets and an eligible driver. Require 5% lower
pooled RMSE than both the held and official forecasts on each half
at both sites with no day of lead more than 5% worse than either.
Missing clocks and fallbacks count against support. Historical delivery
times of the earlier forecast are unconfirmed. This is a replay even
when the issue, target and measurements coincide. No adoption or live
claim. Report all losses.
