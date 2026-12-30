# Can floodwater retention transfer across three Yolo Bypass winters?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-years-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A three-day memory reduced wet area error slightly across winters but lost to the constant baseline. Earlier winters were much more useful for locating flooded ground.

## Question

After the first year offered only two usable dates, can we anticipate observed inundation from other winters and measured local flows?

## Method

Keep the January through May 2011 test geometry and include 1998 and 2006 for this station only. Reject all unmeasured flows and reset the memory after gaps. Test each year with all its own camera outcomes withheld.

## Measured

Report scene support, coverage, errors by date and sensitivity to extent, terrain connectivity and cloud exclusions.

## Results

There were 328 approved daily discharges in January through May of 1998, 2006 and 2011. Twelve of 26 Landsat 5 scenes passed the main clarity screen, six also had measured discharge and three had a prior clear footprint in the same winter.

With a whole winter withheld, wet area error averaged 11.40 percentage points for same-day flow, 11.06 for a three-day drainage tail and 10.49 for a constant. One and seven days gave 11.40 and 11.56. With one date withheld the three-day tail instead raised error from 7.35 to 7.76.

On three dates with a previous clear picture, holding its wet fraction missed by 19.87 points and both instantaneous and three-day flow missed by 9.39. The stricter cloud screen erased the three-day advantage in the full-width test. Halving the width gave 7.08 for instantaneous flow and 6.87 for delayed release.

Using the same three-day total area, filling low ground first disagreed at 18.53% of observed locations. Using positions where other winters had standing water lowered that to 12.03%.

## Physics

Delayed drainage is plausible, but the flow memory is an index without a volume budget. It failed the robustness checks.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Withhold the memory rule. Examine the missing spatial information independently of the total area.

## Limitations

The six measured matches span only three winters. January through May observations are sparse, and no measured flow was supplied across gaps.

The most recent observed footprint is a valid control over shared pixels only. Other winters include observations later than the target date. This is a reconstruction, not an issued prediction.

## Reproduction

Follow README.md in tools/validation/delta_flood_lift_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all seven result files.

## Record history

- 2026-12-30 · Registered after the 2011 support check and before retrieving new years, estimating extent or calculating any performance.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,042 count checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-years-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-years-20261230.json)
