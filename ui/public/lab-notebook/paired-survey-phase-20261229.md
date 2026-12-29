# What if the uncertain part of the tide is the clock of reversal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-phase-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A common clock shift plus layer offsets made the 14-day probability error worse in all four groups compared with the unmodified path.

## Question

Can uncertain timing explain the gap between the full residual path and the simpler fixed offset through the hour?

## Method

Use the model velocity vector along the channel in both layers. For every prelaunch ten-reading error path, project its deviations onto the two predicted local time derivatives over that hour to estimate a common shift in minutes. Bound its magnitude at half an hour. Remove that derivative term and take the mean residual by layer. Forecast each hour by moving the full predicted tidal curve by each inferred shift, interpolating once per minute and adding the remaining pair of offsets. Clamp outside the original forecast. Also test only the time shift and only the path mean. Keep the original hour and its outcome fixed. Use the frequency budget from the capacity test.

## Measured

Use the same primary sustained hourly event and 2 cm/s threshold. Compare average station Brier errors and all matched signed hits and false alarms separately in the Bay and elsewhere. Require no loss in either count compared to the direct point rule at matched budget in either group, no campaign with fewer correct warnings, probability error lower than the historical frequency with no site loss over 5%, and retention under each campaign omission. Keep five-day and day-14 scores separate. Treat any material deficit in warning count as a comparison failure. Require at least 80% full hours in history and in targets and 1,000 complete ten-reading paths. Apply to earlier 30 and later nine separately. A phase correction must beat both averaged offsets alone and time shifts alone in each group and beat the original path Brier error at both sets of sites. A fitted shift is a sensitivity test and cannot identify an instrument clock error.

## Results

The estimated shift and offset scored 0.068061 on earlier Bay sites and 0.096703 elsewhere, against 0.066814 and 0.092318 for whole paths. Simple hourly mean offsets scored 0.065730 and 0.092514.

The new Bay stations scored 0.084519 with the shift, 0.078970 for whole paths and 0.079151 for mean offsets. Shifts alone scored 0.083670. The other new sites scored 0.045416 with the combined correction against 0.043756 for paths and 0.043530 for mean offsets.

Shift plus offset improved the earlier Bay first five days from 0.083356 to 0.080407 but lost 13 of the 208 correct calls in the fortnight at a fixed allowance. Shifts alone supplied only 24 of 55 allocated alerts at the newer sites outside the Bay.

## Physics

Moving two layers together can explain a common timing error. A current that changes direction at only one depth cannot be described by just moving the clock.

## Prediction

The timing experiment fails on the full period. Its shifts represent an approximation to the model residual and do not identify a faulty instrument.

## Decision

Reject the common clock correction. Check whether recent changes in vertical shear vary with river discharge and wind before changing the physics.

## Limitations

Development study at the 30 previously opened NOAA deployments from the earlier uncertainty work and nine in this study. Use the earlier 30 as a separate transfer check. Reconstruct inputs only from the first 28 days, with no observed verification time controlling a forecast. Keep the same nominal six-minute grid, sustained two-reading event and support as the hourly study. Report exclusions. No new survey retrieval or reserved tests. The records are short and correlated. No deployment.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-phase-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-phase-20261229.json)
