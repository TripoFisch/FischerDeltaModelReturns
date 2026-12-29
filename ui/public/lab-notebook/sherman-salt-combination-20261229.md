# Do two small gains survive combination at Sherman?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-salt-combination-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A modest starting salt correction and either earlier channel change improve 201 of 233 station comparisons. Discharge slips slightly and western marsh errors barely change.

## Question

The narrow raised margin and a more sluggish side route both cleared the original six cases separately. Can we also improve the earlier depth-mean salt state?

## Method

Rerun thinmid and deepstrip from scratch with identical forcing. Preserve one unmodified copy to check against every original output. Apply the precomputed inverse and its time-averaged counterpart to the earlier restart. Compare against the same salt experiment on the original water and each unmodified geometry replay. No observation after launch in the analysis. Resolve any mismatch in channel labels, cell count, launch storage or observation order before scoring.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Compare the unmodified solution, changed geometry without extra data and matching salt solution without geometry. Check that constant controls keep input and output hashes and all earlier water flow guards. Add the two western marsh stations on available times and the recovered November panel as independent veto checks. Flag any changed transport geometry when reusing an earlier initialization vector. Withhold promotion if margins are sensitive to the reporting clock or gauge error.

## Results

All twelve control replays reproduce the earlier arrays. The six-start mean conductivity error of 433.93 µS/cm changes to 433.66 or 433.69 from the water edit alone and 432.84 or 432.86 with the time-averaged update. Typical relative reductions are small. Week-two mean reductions are 0.34% and 0.39%.

At the five better aligned sites we move from 10 to 12 wins out of 15 against DSM2 QUAL. Errors average 605.07 and 606.29 µS/cm against 616.17. On five days the two win 11 of 15, averaging 590.85 and 591.67 against 606.86. Across seven locations both win 16 of 21 over the full common period.

The original 96 of 231 wins over the last reading and 113 of 220 on day 14 are unchanged. A 5% verification veto never fires. The largest such losses are 3.80% and 2.98%. The extra November stations pass.

The average discharge error rises from 265.82 to 265.88 and 265.99 m³/s in the two geometries. Errors increase at 21 and 18 of 24 comparisons. The largest loss across all flow windows remains below 0.19%. The last day in the western marshes gets slightly worse.

## Physics

Different effective storage and a better estimate of salt at launch have separable effects. Restart geometry still uses a fixed approximation for the inverse weights.

## Prediction

The combined changes help the traditional comparison but move discharge in the wrong direction and leave late western error unresolved.

## Decision

Keep the salt estimate under study. Withhold both geometry combinations from general use.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-salt-combination-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-salt-combination-20261229.json)
