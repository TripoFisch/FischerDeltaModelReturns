# Can a longer weather forecast follow the Willamette upstream?

December 27, 2026 UTC at `da5cd9c48fcc55d40393c8d88c4f4413dddd9913`.
The [earlier replay](../river_forcing_20261227/README.md) reduced
errors for ten completed issues, then ran out of changing upstream
guidance. The [Louisiana checks](../gulf_river_20261227/README.md)
showed that a separate NOAA ensemble extends to 30 days on some
US rivers. Check its applicability to the two existing upstream
drivers only. Do not read any new measurements or the outcomes
of the sealed forward test at Newberg.

Use NWS station metadata for SLMO3 at Salem (USGS 14191000)
and MCMO3 on the South Yamhill (14194150). Require exact gauge
identity, an explicit NOAA reach link, a consistent river name
and coordinate pair. Record separation and any ambiguity. Check
NEBO3 as a possible competitor link only. A blank or conflicting
USGS ID cannot establish a direct competitor at Newberg (14197900).
Never use downstream forecasts to predict that same station.

For qualifying upstream gauges check the NWPS long range series
for a single cycle with four members and an equal mean, 120
successive six-hour forecasts through hour 720, no missing,
negative or constant series, verified dates, IDs and units.
Require each archive member to match the public forecast at
hours 12, 336 and 720 at both gauges to the greater of 1 ft³/s
and 0.01%. Use the matching cycle in the saved December 27
[member samples](../gulf_river_20261227/archive.json) when
possible. Require the original availability time for that check.
Identify which byte ranges are needed. No error scoring here.

Confirm that the frozen ten historical origins on December 4–13
and both published age rules allow six-hour targets to continue
each driver at its final bulletin value, through its last required
time in the fourteen days. No retrieval of future observations.
Proceed to a separately registered comparison only with both
upstream links and both timing checks verified. Publication and
reach identity alone provide no evidence of improved forecasts.
