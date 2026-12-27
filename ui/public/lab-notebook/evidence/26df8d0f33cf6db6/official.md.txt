# How close is Longview to NOAA's original temperature forecast?

Registered December 27, 2026 UTC on 48a71d3e28902bc7a3cc823ea84191e0f7748a43. Use
the [fixed Longview replay](memory.md), its held control and both
cutoffs. Use exactly the same origins and unflagged targets in the
NOAA [SSCOFS forecast station archive](https://noaa-nos-ofs-pds.s3.amazonaws.com/).
Capture each file and Last-Modified header separately. Use the full-hour
targets strictly later than file modification, up to 72 hours from
the nominal cycle. Anchor the model timestamp sequence at the cycle
with 360-second spacing only when all stored values are within one
second of expected and unique. No nowcast or later forecast substitution.
Do not score absent or unconfirmed competitor periods.

## Vertical comparison

[NOAA's assessment](https://tidesandcurrents.noaa.gov/ofs/publications/noaa_70292_DS1.pdf#page=31)
compares at the sensor depth. The [inventory](inventory.json) identifies
SSCOFS station long, about 239 m from the gauge. The CO-OPS temperature
sensor is 2.39 m below mean lower low water. The mean sea level is
0.614 m above it. The local datum has no numeric NAVD88 offset in this
response. Interpolate the forecast at the **nominal immersion of 3.004 m**
using only its predicted water column thickness and reported sigma
layer centres. Require positive depth and adjacent valid layers that
bracket this immersion. No observed water level at a future time may
adjust the forecast. Report this approximation as such.

Also calculate bounds on absolute forecast error across the entire
reported temperature profile at each hour. The smallest possible error
is zero if the measured temperature is inside its span and otherwise
the distance to the nearest end. The largest is the distance to the
farthest end. These diagnostic bounds use observations after prediction
and deliberately favour or penalize NOAA. They are not forecasts or
selectable layers. Publish no precise sensor-level win on the basis of
an uncertain depth. Keep this check separate from the published map.

Require at least three starts per season with 80% of otherwise eligible
hours available on each day. Report RMSE and error spread in °C over the
common window and days 1, 2 and 3, comparing the same observations and
site for the two original controls, the trial and the NOAA forecast.
Report any deterioration. Require 5% lower trial RMSE than the held
control and NOAA's lower error bound across the common window, without
any day more than 5% worse in any season or delay rule, to propose a
forward comparison. Report N/A for unavailable comparisons and all days
beyond agency coverage. No adoption.
