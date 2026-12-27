# Do the upstream estimates come closer on NOAA's first three days?

Registered December 27 UTC at `3804fc5d00aa0c262fcef6d8e9d047573f22be8c`
after the [arrival trial](arrival.md). It improved the first three days
and failed its two-week rule. Inspecting the same period against NOAA
is a separate comparison. It cannot reverse that decision.

Use all 2026 starts in [the paired study](coverage.json) qualified
at both delays. Freeze both regressions and all controls. This is a
selected historical sample, with some prior temperature studies.
Check only the 03 UTC [NOAA SSCOFS archived forecast](https://noaa-nos-ofs-pds.s3.amazonaws.com/)
at each nominal start. Follow the [earlier Longview comparison](../columbia_thermal_20261227/official.md)
for location, forecast time and depth. Keep the receipt and hash, require
an original file time at or after the cycle and before the target. Require
the same station position and 721 times within one second of schedule.
Compare the model station near gauge 9440422 at nominal immersion
3.004 m. Report lower and upper bounds using its entire temperature
profile. Never adjust the depth to fit later measurements.

On identical gauge hours report RMSE, bias, error spread, counts, file
gaps and start-level range across eligible hours through 72 and each
lead day separately. A candidate for a future paired trial needs at least
six starts per season at each delay with 80% coverage on each day after
publication, 5% lower pooled error in every season and delay than both
the hold and even the most favourable profile bound, and no day worse
than either by over 5%. Include all common hours even on sparse starts.
Report missing data if unsupported. No comparisons beyond 72 hours,
no claim that this replay was issued, no production or fishing change.
