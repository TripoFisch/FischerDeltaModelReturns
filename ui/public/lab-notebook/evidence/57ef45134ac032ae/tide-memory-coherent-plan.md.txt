# Can tide agreement protect gauges where the regional average hides a loss?

The five-day average improved while many individual stations deteriorated. Can the coherence of the old and new tidal response identify where to trust them?

## Procedure

Register after opening the prior aggregate comparisons. Keep all cases in existing diagnostic groups. No new observations. Compare the latest local tide with the long harmonic forecast and the older restored tide. For each available gauge, find the agreement between the two adjacent weekly estimates of local tidal variability at the same times in the first 120 forecast hours. Remove each mean. Use twice the mean product divided by the sum of mean squares and clamp to [0,1]. Include 5 µS/cm or 3% of the recent level as a floor in the denominator, and repeat without a floor. No training on calibration errors.

Give the five-day transition that fraction of the total weight against the long component. Test its complement as a deliberate challenge. Independently suppress only the return of the older salt level, in proportion to agreement between the long-window level and the closing reading, using the latest tide's standard deviation and the prelaunch floor as a scale. Test a fixed half and a full return suppression. A second alternative takes the pointwise median of the long component, the five-day transition and the latest weekly estimate.

For a broader safeguard compare forecasting each gauge with the fitted five-day blend when available, otherwise reverting to a direct weekly tide with its own quality gate. Challenge the fallback with basic tidal forcing, holding, or an average of the held value and the tide. Include relaxed support separately. Compare on days 1–5, full, week two and last day plus coverage of matched 2026 controls, hold and QUAL. Show 24-reading checks separately from 80% windows.

## Evidence and decision

Require both a lower mean than the previous blend and a reduction in losses over 5% against the long control in calendar and recent groups. Separately require broad gains over direct weekly tides and holding on the larger support. Retain named adverse cases.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Limits and scope

This is an open follow-up. The earlier average and loss counts motivated the new question. Coherence measures local tide repeatability without implying the future is stationary.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.
