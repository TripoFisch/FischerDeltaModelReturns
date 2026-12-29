# Does subtracting measurement uncertainty from the initial salt error protect the western gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-band-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Keeping just the discrepancy shared across seven days improves both marshes on average and survives the registered sensitivity checks.

## Question

A common weekly residual survives rechecking the target, but the two-sided test overstates it in some early windows.

## Method

On the original fixed water, estimate a signed weekly increment as the smallest daily residual consistent with all seven days, and alternatively use the median minus its median absolute deviation less a three-percent uncertainty in observed magnitude. Include a zero crossing veto. Apply these under the original geometry, both meter shifts together and opposed, both preissue clock shifts and the second location. Repeat target perturbations. No observation beyond cutoff enters the analysis.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. At the two marsh stations require lower mean and non-increasing median relative errors across starts, week two and day 14 separately and no >5% station-window loss over matched support. Report both map alternatives and held values. Original point and release corrections stay in scope even if their global contribution is small. No calibration on verification time.

## Results

On twelve station starts, mean RMS error drops from 4,030.96 to 3,240.83 µS/cm at the agency locations. Ten of twelve improve. The mean relative change is −14.47%, distinct from the 19.6% drop in the mean in physical units. Holding the last reading wins seven of twelve and averages 2,642.14.

Week two drops from 4,033.58 to 3,496.97 µS/cm. Day 14 drops from 3,971.12 to 3,547.81. On 233 ordinary pairs, including the prior point analysis, 433.93 becomes 433.08. The better aligned DSM2 comparison is 607.4 versus 616.2 across 15 paired cases, with twelve wins. In the first five days it is 592.5 versus 606.9 with eleven wins.

The alternative based on the median, daily scatter and scale uncertainty gives 3,267.6 at the western sites. A persistent low reading at Sunrise on the November 19 launch produces just over 5% deterioration on days three to five. The smallest common residual stays below that threshold.

## Physics

The seven daily blocks remove most of the response to a single large error. Remaining disagreement could also reflect the supply to the marsh, position or a sustained scale error.

## Prediction

This is a starting-inventory gain on six familiar simulations. The ordinary-site results include an earlier separate change.

## Decision

Carry the smallest persistent discrepancy into a separate September test and isolate its marginal benefit. Withhold the alternative.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Registered in response to a failed perturbation, using revised historical forcing. A three-percent stress is an assumed uncertainty, not a gauge specification. Do not change the live implementation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-band-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-band-20261229.json)
