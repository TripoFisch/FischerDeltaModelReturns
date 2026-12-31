# What if a steady change lasts for just one tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-context-20261231.html) · Forecast verification · 2026-12-31 · completed

Requiring a rise to persist through the issued forecast lowered fortnight conductivity error at all 23 stations relative to both original forecasts. It still failed the newer short tests and did not pass the adoption rules.

## Question

Can the full issued trajectory and earlier verified gauge departures distinguish a brief excursion from a persistent front?

## Method

This is exploratory follow-up to delta-drift-20261231. Retain its sealed 875 station launches and unchanged forecast support. The full dates have been examined. Use no later measurements. Preserve the separately locked noon test, which remains the original proposal. Retain the published numerical predictions, holding, the previous combined and joint rules. Include both marsh salinity forecasts as a separate transfer check without channel weights.

First use a longer view of the numerical trend. The entire model trajectory is available at publication. Only allow the previous joint correction to relax the local mixing bound when the final trend and the trend at this lead have the same sign. Limit the release fraction to the smaller of the current and final persistence ratios. Keep the prior ramp and donor agreement. Retain the earlier combined forecast where spatial support is absent.

For three alternatives test whether an early reading warrants the magnitude or direction of that correction. Use at most 72 hours of pre-issue measured values and previous published Sturgeon forecasts with matching site, source, element, field and units. Require acquisition proof by the current nominal issue, measured and target time after the older publication and within its first 25 hours, and both times by the current issue. Use only exact quarter-hour clocks in the archive for these error estimates, without interpolation. When two forecasts cover a reading, take the most recently published one. Require at least 12 errors and 12 hours of span, otherwise retain the longer view. Do not silently exclude older releases. Count them separately.

In all three alternatives start from the longer view. Bound the proposed shift away from the current issued value to the upper quartile of previous absolute errors. A second rule uses the signed median of earlier observed minus predicted concentrations. Permit only a change of the same sign up to that median’s absolute magnitude. A third tests whether the sign varies by tide. Use the same median rule using only errors within one eighth of the principal lunar semidiurnal period of the target phase, allowing for wraparound. Require at least three such errors, otherwise use the overall median. These three bounds apply up to nominal hour 25, then interpolate to the longer view by hour 50. Preserve every later value exactly. Test clocks, sign reversals, prior releases, insufficient availability and nonnegative concentrations. Seal predictions using only the earlier ledger before opening a separate verifying store.

Require both issued errors reproduced at all 350 station-days. Test the original full, day 14, three-day and one-day checks from the preceding trial, exact times and later starts separately. Require improvement over issued and DSM2 in both median gauge RMSE and pooled absolute error, and over holding on eligible starts. Require no station over 10% worse than issued and no increase in exact-time full median against the old joint estimate. Require no worsening of either full-median or full absolute error against the earlier combined estimate. For conductivity require the three focus stations to beat issued, the day-14 gains relative to combined at MDM and VCU to remain, and full GSS and SDC errors to improve on issued. A passing method requires future verification, never automatic promotion.

## Measured

Comparable 14-day forecasts and alternate short windows on the same measurements

Counts and source releases of earlier short-forecast errors available before launch

Effects on Georgiana Slough, Sacramento River above the Delta Cross Channel, Middle River and Victoria Canal

## Results

The archival check reproduced all 56,418 paired salt measurements across 350 station days. For the 51,890 conductivity pairs, the candidate’s median station RMSE was 33.79 µS/cm compared with 81.45 issued and 82.41 for DSM2. The issued forecast had beaten DSM2 at 7 of 23. The retrospective estimate was closer at 23 of 23, with gains from 2.36% at Georgiana Slough to 74.80% at the Delta Cross Channel. These dates informed the design.

The estimate beat DSM2 at all 23 conductivity stations on day 1, at 19 of 23 on day 14, at 20 of 23 for the later three-day test and at 15 of 23 for the latest next-day test. On day 14 the median was 57.57 µS/cm against 135.18 issued and 133.63 for DSM2. The full exact-time check retained just 13 gauges and all 13 wins, but rose from 30.29 to 30.31 compared with the prior joint method.

Georgiana Slough improved from 9.63 to 9.11 µS/cm and the Sacramento gauge from 10.15 to 9.67 against the earlier joint estimate. Middle River and Victoria Canal retained day-14 errors of 18.28 and 17.72. Across supported fortnight launches the candidate beat holding at 17 of 23 conductivity gauges, with median 29.54 against 44.65.

The latest next-day median of 33.21 µS/cm lost to 33.18 for holding. At Antioch in the later three-day test error was 976.61 against 845.38 issued. False River and Grant Line Canal also exceeded the next-day loss limit. The marsh next-day estimate at 0.52 PSU lost to 0.45 for holding.

Earlier error checks were possible at 480 of 790 eligible starts. In the latest block, 4,431 of 5,023 earlier comparisons came from a different model release. Grant Line had no exact quarter-hour comparisons in those four starts. The additional constraints failed to improve the full conductivity MAE, which rose from 143.56 to between 146.59 and 151.62 µS/cm.

## Physics

Making the trend survive a later reversing tide helps distinguish an initially one-way excursion from persistent transport. The test changes a station estimate, without correcting flow or conserving salt within the channel. Its smallest advantages may be sensitive to gauge uncertainty or correlated launch dates.

## Prediction

The result is a promising retrospective station test. Its weaker recent starts and measurements used repeatedly across the forecast window limit what the full result establishes. Earlier forecast-error rules add little when gauge clocks do not coincide.

## Decision

Keep the existing public forecast. Test the persistent-trend rule on a separately sealed future window and assess sensitivity to individual launch days and gauge errors.

## Limitations

A previous forecast can come from an older version. Its past error may not apply to the new solution. These overlapping runs have already contributed to earlier experiments.

A corrected station reading does not change the solver water balance. The complete model trajectory includes all original publication inputs.

## Reproduction

Follow README.md to recheck the four synthetic controls, the locked trajectory hash, accepted historical comparisons and all eight decisions. Inspect the different issue periods and exact-time support separately.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the existing public forecast. Test the persistent-trend rule on a separately sealed future window and assess sensitivity to individual launch days and gauge errors.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-context-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-drift-context-20261231.json)
