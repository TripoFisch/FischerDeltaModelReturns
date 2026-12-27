# Does a short-lived correction at Little Falls help as the water changes?

December 27 UTC on `511ae26e598d03b74908300d948636552164c830`. The
[unadjusted transfer](protocol.md) and [error accounting](budget.md)
showed large but inconsistent errors. A correction kept indefinitely
can amplify an old mistake. Test a fixed short-lived adjustment on
earlier months that have not been used to measure these methods.
Do not select settings on October–December. No production change.

Freeze the first Little Falls NOAA issue each day, independently
for April 1 through June 30 and July 1 through September 29, 2026.
Use the same [Iowa State archive](https://mesonet.agron.iastate.edu/request/hml.php)
for all three gauges. Preserve all files, issue times, checksums
and missing periods. No interpolation or replacement of observed
targets or later issues. Require the same eligibility
rules in the [short transfer plan](protocol.md) for the upstream
issues, native times, controls, gauge, units, discharge flags,
validity and shared clocks. In particular require 42 hours
remaining when using a prior 6–36 hour-old input. The 42-hour
screen deliberately leaves the end of the official forecast untested.
Use the same Little Falls discharge source for April 1–October 1,
including the previous day for onset. Use both 2 and 6 hour reporting
delays, with the latest measured whole hour no older than 12 hours.
Require the saved source modification timestamp to be no later
than the issue even for the held control. If this leaves insufficient
data, report the missing archive support without using later revisions
as issue inputs.

Use both upstream departures six hours before arrival, without
optimizing travel times. Require support for both upstream signals
at every departure and also at the last measured outlet time minus
six hours. Compare the same seven target readings over the next
42 hours for all methods.

* Keep the two upstream forecast sum as one control. As another
  add the entire mismatch between the observed outlet and the sum
  routed to that reading's time. This equals the earlier two-branch
  change method. Keep the held reading and the current official
  Little Falls forecast as separate controls. The official target
  forecast may never feed a prediction.
* Trial a correction equal to that same initial mismatch multiplied
  by exp(−hours since the reading / 12). Twelve hours represents
  two native forecast intervals. The decay is a test assumption.
  Floor all resulting flows at zero.

Require at least 30 complete starts in each period at both delays
with at least 12 starts in each half by date. Compare RMSE, bias,
10th and 90th percentiles and spread over starts in m³/s through
24 hours, hours 25–42 and jointly. Report distinct dates or hours.
Require at least 5% lower pooled RMSE against every control and no
band more than 5% worse in either period or delay. Require a
majority of starts with a smaller error than both NOAA and the
held reading. Report every failure. A pass supports a prospective
comparison only. No same-day evidence of receipt beyond the archived
issue timestamp is assumed. No ranking at later leads.
