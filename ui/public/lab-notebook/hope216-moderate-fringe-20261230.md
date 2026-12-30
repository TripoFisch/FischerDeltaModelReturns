# Can a graded water level recover the shoreline between ordinary and broad flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-fringe-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Allocating the same expected wet area by earlier water frequency helped overall and failed the high-flow guard.

## Question

Can a measured stage-to-area curve and the bank solver place the flood margin more accurately than either a binary cutoff or unconnected submerged land?

## Method

Training uses the currently registered earlier imagery through 2019 on the conditional NAVD88 scale, with whole-calendar-year exclusion in development. The three later seasons remain closed. The main area is the previously fixed, homogeneous shelf outside mixed bank cells. Fit nondecreasing visible fraction by station stage on dates having at least 65 percent shelf visibility. Check a separate curve for each side of the road and rail corridor. Fit primary QA flags only.

Apply the predicted fraction either to one connected reach or to two compartments. Rank by the fraction visibly wet on training days, with a symmetric one-observation prior for rare views. Break ties by shorter distance to the mapped canal. Preserve exact tie groups at their midpoint to avoid invented geographic gradients. Compare this profile to one using canal distance only and one using local wetland category before frequency. Compare unrestricted marginal placement with route-limited placement through submerged four-face cells to the mapped canal. Keep the original levees and the original bank calculation beyond the shelf. A visible area is not used as stored volume.

Test the unaltered connected bank, static water map and earlier 300 m and combined classes with and without the 100 cubic metre per second descriptive switch. For new stage curves compare a separate upper continuation back to surveyed access at the first recorded two-channel stage of the other years and a continuation at the highest ordinary single-section stage. Check monotonicity on synthetic shelves, permutation invariance, route containment with disconnected cells, finite support, physical area and translation of vertical datum.

## Measured

Compare both masks in all earlier winters and separately on the six moderate dates. Require gains over the static, original and 300 m switch comparisons in pooled error on both masks, no increase against unaltered access above 100 cubic metres per second, a gain after dropping the largest favourable date, and no harm on moderate views before calling this a candidate for transfer. Report when forcing current hydraulic contact fails. This test concerns position only.

## Results

The 39 primary views covered 249,367 observed pixels. Static water missed 51,886. Connected elevation missed 35,059 and the earlier 300 m switch missed 24,739.

Ranking separately on two sides then reverting at observed parallel conveyance produced 23,617 errors. One frequency rank with a switch at the highest single-section level gave 23,701.

The latter caused 7,363 errors above 100 cubic metres per second, worse than 7,077 for connected elevation. The alternate label also regressed at high flows. No candidate passed.

## Physics

An area curve and an ordering of wet ground can move errors between ordinary and high flows.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Preserve the area and path checks as controls. Investigate a contour estimator that does not force an upper switch.

## Limitations

The crossing and historical land classes have unknown dates of operation. The station is upstream of some water and a shelf is not a complete hydraulic domain. Directly wet isolated fields may have other sources. Existing strata were inspected in earlier screening work.

A historical water occurrence rank cannot locate an unobserved drain. Missing cells and vegetation can bias it.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:37:10.189246+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-fringe-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-fringe-20261230.json)
