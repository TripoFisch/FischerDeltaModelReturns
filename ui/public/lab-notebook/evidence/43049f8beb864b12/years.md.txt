# Three winters without filling missing flow

The January to May 2011 inspection returned only two clear dates with daily
flow. Preserve the unsupported result. Add January through May 1998 and
2006 at the public Woodland floodway gauge and the same Landsat windows.
Only daily discharge and the local image classifications enter. No reserved
forecast, other site, species record or declared breach case is involved.

Use the [original plan](plan.md). Withhold an entire year at a time as well
as the single-day control. Require four clear measured dates across years
and two distinct dates from other years for a test. Do not carry a memory
index across a gap or equate a missing flow with zero. Include all full
and partial support records. Persistence uses the most recent prior clear
view within season even if that earlier day lacked discharge. Compare on
identical pixels. Never backfill a year with a later photo.

Use nondecreasing least squares with pooled flow ties, linear interpolation
and flat extension to predict wet fraction. Wet the lowest ground first
or use the lowest barrier along paths entering the north edge of the
window. Terrain ties use row order, barrier ties use terrain first. Test a
third unconventional placement by ordering cells by frequency of water in
training photos then terrain. Test a two-pixel cloud buffer and half the
width. Area and location should improve against instantaneous discharge
and the previous footprint in every primary contrast to warrant transfer.
The prior area, not the gauge, is withheld for this retrospective diagnostic.
No later images from a test season enter that season's primary mapping.
