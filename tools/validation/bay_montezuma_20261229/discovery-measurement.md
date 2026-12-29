# Instrument support fixed before simulation comparison

## Which water is measured?

The [DBI registry](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=DBI)
places the instrument near the east entrance at Indian Slough. The
agency location falls at (398, 350) on [the 2022 USDA aerial](discovery-dbi.png).
It is on the levee, about 15–20 m from the apparent channel bank.
A pump station and pipes are visible. Their operation and the
instrument's attachment point are unverified. The nearest DWR axis
is channel 237, 145 m away. Model node 197 is 478 m away, at the
bend. The current model represents no channel between that node
and its lumped pool. The station projects about 305 m along the
predeclared east trace and 58 m off it. It lies at the eastern
entrance geographically, but it is not collocated with a solved
point.

The [DBD registry](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=DBD)
places that instrument at (417, 347) on [the 2022 aerial](discovery-dbd.png),
just west of the road by the end of a residential waterway. The
visible water starts about 15 m west. It is more than 2.7 km
from the west modeled entrance. No hydraulic relationship to
a separate lake across the road is inferred.

For the original one-body representation, DBI is the eastern node
proxy, DBD the interior pool proxy. Report centered differences
with these limitations. The western opening has no independent
stage in this test. Keep an inner-mouth alternative in which both
measure the pool. This makes the modeled head zero and bounds a
possible support error. Also show a continuous proxy that interpolates
from the node to the lumped body by distance along the predeclared
east entrance trace, including shifts ±50 m along that trace. The
choice tests location sensitivity only. No linear distribution of
pressure loss is asserted. A 50 m DBD displacement cannot move
that station to an external model channel. For a later resolved-mouth
model, require a mapped support test at the instrument. A physical
claim about flow direction needs an independent local velocity record.

## Vertical datum, evidence and clocks

Both state records identify event sensor 1. The stations report water levels
in feet. Their historical notes describe a 2006 vertical datum change.
There are differing datum adjustments in the station headers. The
source elevation histories are compared in their native units.
Raw offsets are diagnostic only. No bias removal is applied before
reporting raw means. Centered level, paired head and phase do not
require a common zero. Do not use mean head alone to identify a valve.

The original [fixed-clock assessment](compare_labels.py) established
that CDEC JSON date strings follow fixed UTC−8 and the CSV uses local
civil labels. Request bounds use civil time. Cross-check against
the simultaneous reading in the second format. A fall-back ambiguity
flagged the end of the October 18 start. CSV ends at 01:00 Pacific
on November 1 and JSON goes from October 31 at 23:45 to November 1
at 01:00 standard time, outside the physical interval. Withhold the
ambiguous and out-of-window label. Never shift the pressure estimates
to line up with a sensor. Keep values accepted by both source formats.
The two downloads are views of one measurement, not independent gauges.

## Opening controls

Keep the original solver and directed opening, the previously tested
minimum law, a symmetric two-way entrance and a two-way case with
unchanged total ebb conductance. The area-based alternative did not
qualify. The 10 m DEM left large portions of both inlet traces
unmapped. This is independent of their gauge scores. The finer
numerical alternatives at the same old law are separately identified.

Use matched samples in feet. Screen each available full-window
record and 120 h and second-week subset with at least 400 pairs
covering two tidal days. Fit the shared M2, S2, K1 and O1 terms and
linear trend used by the original gate timing test. Report signed
phase lag relative to the instrument. For the head comparison use
the smaller signal's amplitude before interpreting phase. Withhold
a signed phase comparison when its measured or simulated harmonic
is under 0.01 ft. Also report peak absolute error and median
absolute error about the mean. Preserve the predeclared relevance
tests and qualify a support-sensitive answer.
