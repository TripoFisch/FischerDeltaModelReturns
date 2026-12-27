# How close did NOAA and the local estimate come on the same hours at Tacoma?

Registered on December 27 UTC at `e769a47a8c9d7c9760d98f2b88f7ff90ee4ef1dd`. The [temperature inventory](protocol.md)
found the closest SSCOFS forecast station at 17.7 m from the gauge.
[NOAA's study](https://tidesandcurrents.noaa.gov/ofs/publications/noaa_70292_DS1.pdf#page=25)
lists sensor 9446484 at Tacoma for water temperature. Use only the
unique `tccb` profile there, in Commencement Bay. No temperature
errors have been assessed at this site in this work.

Use all ten archived forecasts at the times in [the local replay](memory.md),
with original hashes, time axes, location checks and publication times.
Require full six-minute series from issue to hour 72 as for the
[Columbia comparison](../columbia_thermal_20261227/official.md). Only
full UTC hours strictly after the source file modification and no later
than hour 72 qualify. Apply identical times and measurements to both
forecasts and both controls at each reporting delay. No score for
absent comparisons. No nowcasts, replacements or numbers beyond
the competitor's forecast. Use the same held and calendar estimates,
same daily time bins and same fixed memory formula.

## Temperature at depth

Use a nominal immersion of 3.465 m, from the sensor at 1.38 m below
mean lower low water and mean sea level 2.085 m above it. This neglects
the changing tide. Interpolate between adjacent valid layers using
the predicted total thickness and archived coordinates. Require the
same station ID, coordinates, positive water depth and bracketing
layers. Also compute the best and worst possible error over each full
temperature profile. Those bounds use observations, giving the agency
an intentionally favorable or unfavorable result. Neither is a forecast.
Keep them separate. No choice of layer using the observations.

## Decision

Report matched hours, times excluded, daily and aggregate RMSE,
signed errors, spread and variation between starts for August and
December and both delays. Require at least three starts per season
with 80% coverage on each of days 1, 2 and 3 after the time exclusions.
Require 5% lower aggregate RMSE than holding and NOAA's best possible
profile error and no day more than 5% worse versus either, in each
season and at both delays. At most recommend a follow-up comparison.
The NOAA products were issued. The experimental estimates use a
modern archive with reporting delays and were never issued. No
operational comparison, deployment or fish verification here.
