# Can one channel and a higher floodplain carry the measured flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-benches-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A two-level section improved the average width, area and speed relative to a single fitted channel. It assigned the wrong width to some intermediate flows.

## Question

At the same measured flow, can a divided section predict velocity, area and width more accurately in an unseen winter?

## Method

Fit a two-level cross section in two winters and evaluate the third. Preserve measured field quality, location and local stage limitations.

## Measured

Compare errors against the earlier uniform rectangle, a single fitted channel, and a discharge-based empirical control. Check agreement between width and the area gained per metre of stage.

## Results

The change in area per metre of stage lay between the measured end widths for nine of twelve within-winter pairs. Of three pairs with the same recorded position, one narrowly failed that test.

With a whole winter excluded, the area-based step reduced absolute width error from 1,120 m for a single fitted rectangle to 514 m, area error from 968 to 755 m² and speed error from 0.501 to 0.341 m/s. The alternative using local stage reduced width error to 462 m but increased area error to 1,177 m².

In 2006 the area-based step assigned about 55 m width at two measured widths of 975 m and 1,640 m. It also missed a 1998 narrow section by more than 1,700 m. Separate resistance estimates did not consistently help.

Omitting the two discrepant measurements reduced the area-based absolute area error to 402 m² versus 635 m² for one fitted width. Speed still worsened in the 1998 exclusion.

## Physics

A broad bank becomes active as discharge rises, but the step supplies a discontinuous width and the transition is poorly constrained.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Do not select the two-level rule for service. Test a graded bank and a direct empirical section curve.

## Limitations

Each test uses the observed discharge. The held measurements are geometry and velocity. These are section reconstructions across winters, not river forecasts.

The local reference and positions are incomplete. A change in reported stage can reflect backwater or a different survey section.

## Reproduction

Follow README.md in tools/validation/delta_flood_boundary_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered after finding direct channel records and seeing example low and high widths. No new geometric relationships or annual scores had been fitted.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,080 position, 216 flow and 36 bank checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-benches-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-benches-20261230.json)
