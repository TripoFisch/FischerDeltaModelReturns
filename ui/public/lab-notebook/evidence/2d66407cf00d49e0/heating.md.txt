# Can issued weather narrow two-week temperature errors for Chinook habitat?

Registered December 27, 2026 UTC at c06ce12d3a7f62bdaaf8f634cac55d2d48cf6eeb.
The [source check](protocol.md) found all 12 GEFS and SSCOFS cycles.
Freeze this single historical test before inspecting forecast errors.
No water predictions here are issued Sturgeon forecasts. The interest
is a credible point thermometer for habitat, without interpreting a
temperature category as a catch or passage prediction.

## Fixed inputs and predictions

Use all twelve 03 UTC starts in the source check, with 336 hourly targets
each, Longview 9440422 only. March and May were outside the previous test.
July and October partly overlap earlier observations. Keep the four months
separate. Use the original [memory controls](../columbia_thermal_20261227/memory.md)
including the two-hour and six-hour cutoffs, maximum two more hours
of staleness, 58 of 72 recent hours, at least six earlier years per
calendar hour and no use of current-year targets as inputs. A hold
repeats the last reading. The calendar averages each UTC hour of that
calendar date in 2016–25. Memory adds the mean local anomaly over the
available history decaying exponentially over 14 days from the last
reading. Earlier water values come from a revised archive with assumed
delays. These timing limits are necessary but cannot prove first delivery.

Test one change. Represent atmospheric heating by adding the integrated
air anomaly to the memory model. Use the archived 12 UTC GEFS control
from the preceding day, linearly interpolated in time between the
prechecked six-hour samples at Longview. Subtract the daily local mean
from [NOAA's 1991–2020 normals](https://www.ncei.noaa.gov/data/normals-daily/1991-2020/access/USC00454769.csv)
at Longview USC00454769. Require the file to predate all origins, all 366
dates with standard daily temperature normals and at least 24 contributing
years. Convert Fahrenheit to Celsius and use Pacific standard time
(UTC minus eight hours) on the hourly integration midpoint. No measured
future weather. Longview's water station does not list an air sensor.

Use a linear heat anomaly budget with fixed sensitivity 20 W per square
metre per °C, water heat capacity 4.186 MJ per cubic metre per °C and the
13.8064 m water column of the SSCOFS Longview station. These are test
assumptions. The local exchange coefficient and mixed depth have not been
estimated. The source is added to the memory tendency, with the same
14-day decay. Starting with zero extra anomaly at the latest eligible
reading, integrate exactly per hour for constant midpoint forcing.
Check zero weather anomaly against the original control. Do not select
a different member, weather issue, parameter, season or clock after
review. The atmospheric term omits solar radiation, detailed evaporation
and upstream heat. An air anomaly is an approximation to heat forcing.

## Outcomes and decision

Report RMSE, bias, 10th and 90th percentiles of signed error, distinct
hour and start counts, each day and days 1–3, 4–7 and 8–14. Give counts
by the fall Chinook temperature bands at 18 and 20.5 °C. Count events
as hours. Report observations crossing either threshold separately from
false warm forecasts. Overlapping horizons cannot provide independent
uncertainty intervals.

Match NOAA SSCOFS on exactly the same station, cycle and measured hours
using the [predeclared vertical bounds](../columbia_thermal_20261227/official.md).
Only use targets after the source file time and through 72 hours.
The longer horizon has no SSCOFS comparison. Keep holding the last
reading and the weather-free model separate throughout.

In every month and delay case require two usable starts, the source plan's
coverage thresholds, and 5% lower RMSE than hold, calendar and memory
over days 1–3 and 8–14, with no regression over 5% for days 1, 2–3 or
4–7. Require a strictly positive reduction in the width of the central
80% of errors in week two versus memory, with no more total band errors
than memory or hold. Over matched official hours require 5% lower RMSE
than hold and even NOAA's most favorable vertical bound, with no day
over 5% worse than either. Show individual failures. Success warrants
a separate prospective thermometer study only. No production choice or
change to any sealed forecast.
