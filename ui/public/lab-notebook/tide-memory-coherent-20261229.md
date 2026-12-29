# Can tide agreement protect gauges where the regional average hides a loss?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-coherent-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Checking whether two weeks agreed on the tide cut the number of large losses, but increased average error.

## Question

The five-day average improved while many individual stations deteriorated. Can the coherence of the old and new tidal response identify where to trust them?

## Method

Register after opening the prior aggregate comparisons. Keep all cases in existing diagnostic groups. No new observations. Compare the latest local tide with the long harmonic forecast and the older restored tide. For each available gauge, find the agreement between the two adjacent weekly estimates of local tidal variability at the same times in the first 120 forecast hours. Remove each mean. Use twice the mean product divided by the sum of mean squares and clamp to [0,1]. Include 5 µS/cm or 3% of the recent level as a floor in the denominator, and repeat without a floor. No training on calibration errors.

Give the five-day transition that fraction of the total weight against the long component. Test its complement as a deliberate challenge. Independently suppress only the return of the older salt level, in proportion to agreement between the long-window level and the closing reading, using the latest tide's standard deviation and the prelaunch floor as a scale. Test a fixed half and a full return suppression. A second alternative takes the pointwise median of the long component, the five-day transition and the latest weekly estimate.

For a broader safeguard compare forecasting each gauge with the fitted five-day blend when available, otherwise reverting to a direct weekly tide with its own quality gate. Challenge the fallback with basic tidal forcing, holding, or an average of the held value and the tide. Include relaxed support separately. Compare on days 1–5, full, week two and last day plus coverage of matched 2026 controls, hold and QUAL. Show 24-reading checks separately from 80% windows.

## Measured

Require both a lower mean than the previous blend and a reduction in losses over 5% against the long control in calendar and recent groups. Separately require broad gains over direct weekly tides and holding on the larger support. Retain named adverse cases.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

Among 106 calendar test starts, weighting by tidal agreement reduced losses above 5% against the long estimate from 37 to 8. Mean whole-period RMS rose from 290.85 to 296.45 µS/cm. Across 132 recent cases the number of large losses fell from 36 to 11, and mean error rose from 426.91 to 429.57.

Removing the scale floor increased recent severe losses to 23. Trusting disagreement instead raised regional error to 442.09. Separately moderating the return of the older salt level gave means of 289.74 and 428.44. Taking the median of three estimates gave 292.55 and 426.75.

The direct weekly fallback supplied 81 more qualifying 2026 starts, including August 19 and October 3. The resulting mean was 407.60 across 213 starts, compared with 408.55 for using one week throughout and 576.92 for holding. The calendar sample instead favored the simpler direct tide at 287.28 against 306.93.

## Physics

A repeatable tide is useful for limiting risk. Poor agreement can also indicate a genuine change in salt supply that the model should retain.

## Prediction

The weighted estimate helped the frequency of large losses. It failed the lower-mean condition. The fallback recovers support without adding a fictitious earlier week.

## Decision

Retain both metrics for a fresh test. Do not suppress changes automatically when consecutive weeks differ.

## Limitations

This is an open follow-up. The earlier average and loss counts motivated the new question. Coherence measures local tide repeatability without implying the future is stationary.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Retain both metrics for a fresh test. Do not suppress changes automatically when consecutive weeks differ.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-coherent-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-coherent-20261229.json)
