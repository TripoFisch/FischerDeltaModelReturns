# Sacramento wave transfer plan

December 29, 2026. Frozen before comparing candidate predictions with observations.

## Purpose

Test the effect of the longitudinal projection separately from changing the transport law. Route the 187 km Bend Bridge to Colusa reach and the 40.5 km Colusa to Wilkins Slough reach in hourly steps. Keep the earlier 2018–22 downstream winter gain and loss functions for every travel law. They approximate combined lateral inflow, withdrawals and bypasses. Treat measured upstream history as a diagnostic. Produce two forecast replays separately, one starting again at each upstream NOAA point and one predicting both from the NOAA Bend forecast after initialization.

## Inputs

Use only the three discrete survey archives up to December 2022 for channel fits. Count unique, positive single-channel measurements grouped by field visit and measurement number. The previous river-axis study defines registered distances, direct projection, stable projection and bounded offsets. Retain the original gauge sequence. Fit no projection or transport coefficients to the 2024 targets.

Use the prior hourly CDEC and CNRFC archives for the first 65 days of 2024 and October 11 to December 9, 2024. Exclude missing, negative and million-or-higher CFS readings. Require exact duplicate agreement. The observation clock assumes standard time with 08 UTC for midnight. Sensitivity shifts the target by one hour on either side. Retain all six gauge coverages, actual flags and positive simultaneous weir observations for context. Missing weir values stand for unknown flow.

Compare the 12 UTC NOAA forecasts on January 16 and 30, February 6 and 20, and November 11, 14, 16, 18, 19, 20, 22 and 25. The allowed observation cutoff is 10 UTC on each issue day. Allow at most three hours earlier for the latest reading, initialize over the preceding seven days and carry forward gaps only. Use original source modification time as a publication proxy before the first scored hour, nominal plus 20 hours. Compare complete nine-day deterministic and 14-day ensemble-mean guidance directly and separately. Compute routed estimates from the ensemble mean, without using the individual member order to match stations. The archive's retrospective clock cannot establish real-time data availability. Compare only genuinely observed target hours.

## Methods

The reference is the registered single delay at the earlier daily fitted speed with the winter flow transformation. Compare it with the full historical distributed response, the unscaled Sturgeon wave clock at prior ordinary discharge, its wide Manning speed analogue and the local flow derivative of integrated channel volume. Also try 12 conservative volume cells in series with a constant travel law, a Manning storage law or a normalized field-section volume law. Repeat the latter at 24 cells to expose sensitivity to numerical spreading.

For high-flow trials split the part above the winter knot into a path with double the travel time or a bank store that releases below capacity over 24 hours. These are deliberately extreme controls. They cannot identify a particular active floodplain. Keep the same empirical downstream winter transformation after recombination. Assert nonnegative flow and closure including all remaining storage and lateral gains or withdrawals.

## Decision

Keep every variant and all issue or station losses. Compare hourly flow RMSE and absolute error at both gauges, plus bias, changes over six hours and high-flow timing. Freeze one nontrivial candidate by the smallest pooled development RMSE with no gauge regression, otherwise follow the least-error contender for diagnosis only. Require better shared-sample RMSE and absolute error at both gauges on transfer, no high-flow timing loss, physically closed balances, no chronology breach and a positive improvement under 7-day block resampling and timing and rating stresses before considering further validation. A corresponding gain over both persistence and direct NOAA is additionally required for any forecast claim. Overlapping forecast issues are not independent replications.

Rank the 40 departures from the registered fixed lag on early-period measured-input transfer only. Select on pooled squared error with neither site's RMSE rising. Resolve exact ties by name. Retain the candidate if its eligible pool is empty only as a diagnostic. Freeze the shortlist and all scores before evaluating the later group. Every station and issue remains reported. Score held readings, direct agency predictions and each variant on identical hours within each product. A forecast claim must pass for both products and both geometries of the prediction problem, including the two-reach cascade.

Use earliest maximum on common valid hours in each window for timing when the observation exceeds the historical 95th percentile. Flag maxima on the window edge and report false and missed high hours. Also score six-hour changes and daily means with at least 18 shared target hours. Perturb downstream rates only by plus or minus five percent and timing by one hour. Resample 2,000 groups of overlapping 168-hour blocks within each period. For forecasts omit each issue once. These are sensitivity checks on two previously studied periods with repeated storms, not independent validation or an agency rating interval.

