# How do the issued forecasts compare at the same river sites?

Registered 27 December 2026 UTC, d7311609dd183e500ced58816b25f62d5afa3014. The
[source inventory](protocol.md) found original NOAA issues at Auburn,
Pine Brook and Little Falls, at different times from our own. Freeze the
[existing audit](../field_outlook_20261227/trials.json) through December
27 at 06:00 UTC, the six [issue clocks](inventory.json), [HML discharge
forecasts](forecasts.json) and their SHA-256 receipts. No new model.
These are the same starts used to check the last six hours of flow.
Prior aggregate scores are known.

## Verify clocks, predictions and readings

Rebuild Sturgeon's two Green and four Passaic live issues at each site
from the original ledger. Require published time, captured control,
unmodified input history digest, times, common pair counts and squared
errors matching the earlier audit at each band. Use the original gauge,
source, units and 30-minute measurement tolerance. Keep only targets
and observations after publication, through day 14. If recent revisions
break any control, stop and disclose it. Do not read other regions or
later observations.

## Two distinct questions

* For a direct result require identical issue, target, station, discharge
  and measurement timestamp. Count exact matches. An unmatched issue
  permits no direct win. Do not promote any version on this check.
* As a diagnostic, compare Sturgeon's published curve, its captured last
  measurement and the most recent earlier NWS forecast from each age
  check. Restrict to targets inside that source's original interval. Use
  linear interpolation of forecast flow only between consecutive six-hour
  points. Also report the subset on exact NOAA times. Never substitute a
  later driver or extrapolate this comparison. All three use exactly the
  same measured readings. Report age differences in hours and native
  forecast end. This comparison may favour the later model. No competitor
  ranking from it.

Report paired counts, RMSE in m³/s, bias, median and 90th percentile
absolute error and spread of RMSE across starts per site, by elapsed
forecast day from Sturgeon publication and for days 1, 2–5, 6–10 and
11–14. Keep coverage gaps and losses. Report each site's 14-day model
and last reading on the full sample separately. Time windows overlap.
No repeat fitting.
