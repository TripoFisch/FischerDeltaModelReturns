# Can we recover late water temperature readings without changing an earlier issue?

Registered December 27 UTC at c0992092dba56e9cf40cfc0ba4414fa82eaa43da.
The earlier [regional audit](../auburn_temperature_20261227/README.md)
and Portland timing investigation identified 33 later agency versions
at Portland missing from the archived store. Test a general recovery
rule first on the December snapshot. Do not contact an agency or the
runner. Use no observations outside that archive. No forecast test.

Use exactly the 17 explicit USGS requests, 600 exact hours from
December 1 through 25 UTC. Verify file digests and the original
selection. Reuse only single unambiguous thermometers with the same
physical and flag checks. Refuse a station with excluded stored rows
because the snapshot cannot distinguish those from gaps. The archived
set of present times acts as the control. This is a simulated repair
of known holes. We cannot reconstruct the store at past issue times
or claim a revised series was actually available when needed.

At midnight UTC from December 2 to December 26 inclusive, look for
gaps between present readings in the preceding seven days. Leave
the latest 24 hours to normal fetching. Use at most one bounded
request per station and date, enclosing only the unresolved hours
in that interval. Charge for the full interval, including repeated
hours. Assume the archived version is recoverable only if modified
at least two hours before the check, repeated with a six-hour margin.
Never use modification time as retrieval time. Simulate a new receipt
at the check. Keep original entries even if the archive disagrees.
Stop each gap search once filled or outside the window. Count the
versions that would be added, hours left out, request windows and
total queried hours. Flag gaps near the boundaries separately.

Require recovery of at least 90% of the agency-only hours across the
eligible stations and in Portland at both delays. Allow at most
25 extra requests over this entire 25-day screen and 145 exact hours
per request. Verify duplicate, flagged, null, out-of-range and
late rows cannot enter. In an isolated in-memory store compare a
normal overlapping write with a gap-only insertion that preserves
values, flags and original retrieval times. Require all original
rows and snapshots unchanged, no duplicates on a repeat and no
additional rows visible before receipt. Any failure rules out
promotion. Even a pass justifies only a future read-only trial.
No scoring of forecasts, no changes to real records or fetch logic.
