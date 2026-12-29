# Can a stable but almost invisible signal be distinguished from the gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-observable-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

One bad sample cannot explain the aggregate improvement, but most modeled changes are tiny relative to an instrument scale check.

## Question

Even stable RMSE gains may all be smaller than an instrument offset.

## Method

Compare original, moving-median, two-stage and weekly changes in paired instantaneous values and daily station RMSE. Distinguish a persistent offset from a possible sparse missed reading. Re-score without each largest instantaneous squared-error difference and with one daily block omitted at a time. Show coverage and midnight gaps. Use actual eligibility and include a descriptive three-percent bound but do not call it a measured confidence interval.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Removing the single most influential reading in each matched series preserved 208 improvements. Removing the most favorable day separately at each gauge preserved 192. Mean gains fell from 1.069 to 1.062 and 0.803 µS/cm.

Across station starts the typical median absolute change was just 0.318 µS/cm. A mean 0.56% of predictions moved more than 3% of the observation. Moving all targets down or up by 3% retained 200 or 203 improvements.

## Physics

The three-percent challenge is illustrative. The summary does not establish an instrument confidence interval or the absence of shared drift.

## Prediction

The repeatable direction matters more than fine ranking differences that an instrument may not resolve.

## Decision

Keep both the raw and omitted-day scores. Do not claim the small improvement is independently distinguishable at every instrument.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-observable-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-observable-20261229.json)
