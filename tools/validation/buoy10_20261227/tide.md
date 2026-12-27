# Can Sturgeon's tide baseline predict the range in the estuary?

Registered December 27, 2026 UTC against ef376c39577853bb8c33d691f632f17e6943a254.
This is a water test before using a tide signal for fishing.
Use [NOAA Astoria](https://tidesandcurrents.noaa.gov/stationhome.html?id=9439040)
hourly water heights in metres, MLLW datum. Check every August 1–21
for 2014–25 independently of fishing effort. Omit 2026. At each lead
from 1 to 14, use the prior 30 days ending at midnight Pacific daylight
time on the target date minus that lead in days. This is a retrospective
calculation from revised observations. No new forecast claims or data
after origin as input. No inferred competitor result.

Freeze the [existing 4-constituent tide baseline](../../../python/fdmr_runner/baselines.py).
Use its predicted maximum minus minimum over the 24 hourly samples on
the local target day. A constant residual cancels. Compare with carrying
the range from the last complete day before origin forward. Require all
24 heights for each comparison day. Omit flags indicating invalid samples
and keep missing dates visible. The hold is of a range, separate from
holding a single level, which implies a zero range.

Score RMSE in metres by lead, with 2014–19, 2020–22 and 2023–25 separate.
Report median and worst absolute miss. Advance to an exploratory fishing
test only if every lead has 80% support in each group and at least 10 of
14 leads beat carrying the previous day's range in both later groups.
Report failures at every horizon. Stop here otherwise. No extrapolation
to current speed, access, a river-wide tide or fisheries advice.
