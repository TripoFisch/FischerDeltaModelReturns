# Is one water temperature enough for the New York estuary?

December 27 UTC on `2c413af12eb527d4f11546e4c291d5fca22b6455`. Register
before downloading temperature observations. One limitation of the
[New York fish study](../hudson_bass_20261227/protocol.md) is that
the location of the fish cannot be recovered from a boat interview.
The water model also lacks a public tidal habitat temperature. Here
we check water only. No linkage to interview dates or fish records,
no 2026 outcomes and no changes to published forecasts.

Check hourly NOAA CO-OPS water temperature in °C at The Battery
8518750, Bergen Point West Reach 8519483 and Sandy Hook 8531680
in the [New York model](../../../docs/regions/ny-harbor.md). Use
complete years 2010–25 UTC. Request hourly values with metric units
and GMT timestamps. Reject duplicate times, wrong stations, off-hour
timestamps, nonfinite temperatures or implausible values outside
−2 to 40 °C. Retain unflagged hours only. Preserve source URLs,
digests, retrieval times, station names, missing periods and QA
exclusions. Do not use inferred or filled hours. Archives may reflect
later revision. No assumption that final records were available live.

Compute daily means on UTC dates with at least 20 hours. Compare each
station pair on exactly shared hours with at least 20 per date. Apply
the actual New York striped bass temperature coefficients to those
means. Describe early years 2010–19 and later years 2021–25 separately,
with 2020 in inventory only. Test both spring (April–May) and fall
(October–November), summer (June–September) and winter (December–March).
Report mean signed difference, RMSE, 10th and 90th percentiles and
fraction of dates where the bands disagree. No fish inference.

For any historical temperature replay require at least six earlier
years and three later years with 80% usable dates in each season.
Do not treat two sites as interchangeable unless their shared
coverage meets that rule, RMSE is at most 0.5 °C and bands disagree
on at most 5% of dates in every period and season. Agreement at two
points cannot establish support between them. Any forecast or new
competitor comparison needs a separate protocol and cutoffs.
