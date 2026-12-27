# Does including the Pompton improve the short-range forecast at Little Falls?

Register December 27 UTC on `511ae26e598d03b74908300d948636552164c830` after the
[coverage audit](../pompton_20261227/README.md). Most prior issues
fall just short of 48 hours. Test a different question over 42 hours,
the next shorter native interval, without continuing a hydrograph
beyond its support. The December flows have already been studied.
Use October and November as a separate comparison with previously
unscored flow outcomes. Do not change assumptions after seeing either
period. No live changes or forecasts of fish.

## Controls and cutoffs

Keep the original first daily NOAA issue clocks for Little Falls
(USGS 01389500) in the audit, including all failures. Use October 1
through November 30, 2026 and December 14–23, 2026 separately. On
the seven original six-hour target times after each issue through
42 hours compare the same measured discharge, official forecast,
holding the last reading, and older upstream forecasts. Require
all seven verified targets in an included start. Do not use a
Little Falls forecast or any observation after the input cutoff
as a predictor. Do not count missing later hours as wins.

For December use the [recorded Sturgeon last readings and observations](../green_passaic_20261227/later-pairs.json)
only. Require snapshot publication before the agency start, exact
target clock, matching unit and reading no older than 12 hours.
For October and November take USGS instantaneous 00060 flow in
ft³/s from the day before the first issue through December 2.
Require correct source, unqualified approved or provisional finite
values, unique timestamps and exact hourly measurements without
interpolation. Use a separate historical held benchmark at the
last whole hour available at least six and no more than twelve
hours before the issue. Also repeat at two hours minimum to test
latency. Document revision and availability limits. If archived
readings were subsequently modified, the historical hold is a
sensitivity check only. No October or November observation enters
the main two-branch prediction.

Use only archived upstream forecasts issued 6–36 hours before the
target issue with the latest chosen by time. Require the same units,
sequence and bracket checks as the audit, but require 42 hours
remaining. Reject unsupported inputs, no replacement. Exclude
imputed, missing or erroneous observations. Treat archive timestamps
as nominal issue evidence only.

## What changes

Use a fixed six hours for both lower reaches, one native forecast
step. Pine Brook’s six hours come from the difference in the
[earlier travel assumptions](../green_passaic_20261227/passaic.md).
The Pompton lag is an assumption. Repeat with a 12-hour Pompton
lag. These two lags are sensitivity checks, never selected by error.

1. **Main prediction**. Sum the earlier Pine Brook and Pompton Plains
   discharges at their respective departure times. No additional
   scaling, downstream forecast, held reading or observations in this
   sum. The remaining 58 square miles and net diversions are omitted.
2. **Change from the held reading**. Add just the change in both
   upstream signals since the downstream reading, respecting the same
   time lags. Also show Pine Brook change alone to isolate the added
   branch. Allow linear interpolation at the prior reading only,
   without extrapolation. Floor at zero. Report these diagnostics
   separately when their anchor cannot be supported. A revised
   October or November anchor cannot establish as-issued skill.

Report coverage, errors in m³/s, bias, signed 10th and 90th
percentiles, spread across starts and distinct observations through
24 hours, hours 25–42 and pooled. Require at least 30 autumn and
six December starts independently, 5% lower pooled RMSE than both
NOAA and holding, no period band over 5% worse than either control,
and improvement over both controls in a majority of starts at each
lag and delay in each period. For a two-branch change also require
5% less error than the one-branch change. Only a complete success
can advance to a new, independent prospective check. Report failures,
small samples, temporal dependence and any unsupported clocks.
No comparison to a longer product from this short test.
