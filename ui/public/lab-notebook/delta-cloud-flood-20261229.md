# Can ebb and flood independently confirm which stations represent their reach?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-flood-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Checking whether ebb and flood agree removes several large errors but leaves eight failures.

## Question

A real bias should persist across a reversing flow if both limbs are sampling the same pool.

## Method

Require compatible signed differences separately on earlier positive and negative flows. Preserve the smaller common magnitude after a three-percent stress. Compare a minimum 12 prior samples each way, splitting at mean vs zero transport, and a switch limited to the branch with a verifiable signal.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The short-memory relative baseline produced 12 failing station windows. Subtracting the scale stress alone left 11. Independent signs above and below zero left eight at 428.06 µS/cm.

Splitting at the local mean flow instead left ten. Extending the exposure to a day produced twenty. The short zero-flow split beat holding 99 times in 231 and DSM2 12 times in 15.

Across verification stresses the largest original-site deterioration was still 21.5% with the zero-flow split.

## Physics

A gauge can disagree consistently with a coarse cell during both directions. Agreement is insufficient evidence of a reservoir-wide bias.

## Prediction

The screen helps the worst cases without clearing the loss gate.

## Decision

Require an independent check on how far the signal can travel.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Historical development dates. The prior network gain and severe local reversals have been seen. No special exceptions for a named station. No prospective or operational match and no use of protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-flood-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-flood-20261229.json)
