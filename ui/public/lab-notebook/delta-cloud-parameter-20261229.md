# Does a more accurate clock preserve the initial field when gauge or mapping inputs change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-parameter-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

All three shorter exchange clocks reduced mean error under every earlier input perturbation. The model spread at the additional meters is still consequential.

## Question

The half and two-thirds updates improved the mean and did not set off a single standard full-calendar local tolerance. The stiffness-weighted update has its own mathematical reference. These three must be judged on the same perturbed set.

## Method

Recompute the earlier seven initial uncertainty arms for the centered, two-thirds and minimal stable analytic weights. Preserve previously locked observation increments for the weekly plus displacement field. Stress the inputs by coherent scale, quarter-hour clock, registration at a cell center, reversing alternate increment order and a contrary change under the original convention. Check exact reproduction on a normal run, unchanged water, budgets, all seven original lead windows, the late supplements and two extra stations at either bank. Count the excluded gauges separately.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Across six 2026 launches the two-thirds update averaged 432.21 to 432.30 µS/cm over seven alternate starts versus the unchanged release at 433.93. The centered clock ranged from 432.47 to 432.56. The local analytic weight ranged from 432.26 to 432.36.

All three retained 97 wins over 231 last readings. No local nominal increase exceeded 5% in seven windows. The largest tested increase including support stresses in the original set was 4.27% or less. The restoration of 17 November sites moved the two-thirds full-interval mean slightly the wrong way, by 0.28 µS/cm.

The nominal two-thirds clock beat QUAL in 14 of 15 better aligned tests, 17 of 21 wider. A lower conductivity start reduced that to 13 and 15. The field produced 106,429 forecast substeps against 240,048 explicit.

## Physics

These are concentration updates on identical flow histories. The gain is largely in bias. The severity of numerical stiffness was never inferred from a measured error.

## Prediction

The mean decreased, but the local DSM2 margins and the 17 later records require separate checks.

## Decision

Keep the paired tests for numerical development. No forecast setting changes.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-parameter-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-parameter-20261229.json)
