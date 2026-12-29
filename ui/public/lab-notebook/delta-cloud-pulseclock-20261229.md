# Can a sensible point forecast survive an independently changed advection clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-pulseclock-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A motion-limited sensor correction and the revised time step won 19 of 21 wider DSM2 comparisons.

## Question

Earlier station innovation and motion-informed salt initialization improved early comparisons. An independent clock change might affect a different subset of late cases.

## Method

Carry the already frozen half-tidal decay, travel-aware innovation and impulse rule from the earlier study without tuning. Use the fixed two-thirds and half updates and analytic pair candidate with the combined initial field. Preserve identical control, no point correction and earlier readings only. Stress the prior reading scale, clock, coverage and missing last day. Report both against release and relative to the unchanged clock adjustment.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Mean error fell from 433.93 to 431.04 µS/cm. Of 233 site-starts, 203 improved. The held-reading count was only 98 of 231. The extra September result was 488.28 versus 493.88 with 40 of 42 improvements.

For the five closer locations the mean was 604.1 against 616.2 and 14 of 15 won. Across seven locations it was 849.3 against 859.4 and 19 of 21 won. The losses were 5.63 at Antioch on Nov 2 and 0.21 at Prisoners Point on Oct 18. Three absolute differences were under 1.

First-five-day counts were 13 of 15 and 18 of 21, mean errors 589.3 versus 606.9 and 843.9 versus 860.9. The largest original station stress of the impulse trial with changed clock was 4.14%. Day 14 was 433.35 versus 434.73, with 113 of 218 beating a held reading.

## Physics

A temporary point estimate can help day one while leaving the day-14 result to transport. No change in supplied salt is implied by this output layer.

## Prediction

The clock variants and point alternatives use the same known windows. The wider comparison includes two imperfectly co-located meters and has no Emmaton.

## Decision

Retain for independent issue, altered-input and whole-history checks. Keep the field-only outcome separate.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-pulseclock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-pulseclock-20261229.json)
