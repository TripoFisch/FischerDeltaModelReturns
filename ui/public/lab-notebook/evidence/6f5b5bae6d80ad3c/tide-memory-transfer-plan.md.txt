# Does a five-day transition improve salt forecasts on different calendars?

Can the previously frozen transition beat the earlier station forecasts and holding in a different year?

## Procedure

Rebuild the two previously frozen components. One restores a seven-day tide from an earlier week with a five-day fading offset and half the change in astronomical response including tidal interactions. The other gives the longer tide less weight as residual variation grows. Use its established 28-day detailed and 21-day variance windows with their original fallback to simpler shorter histories. Do not authorize a short history by slicing a truncated array. Always preserve the original time slots.

Start with the recent restoration and give it weight exp(−hours / 120) against the longer control. Compare waiting 120 hours before starting the transition, a hard switch at 120 hours, the reverse association, a constant half, a one-day decay and retaining either component. Evaluate first five days, next nine, whole period, week two and last day. Compare Port Chicago, the other seven focal gauges including Emmaton and the remaining gauges separately. Check year, season, individual launch, omission of one date and station, and matched holding.

Reproduce the 2017 and 2018 endpoints, controls and combination scores first. Keep all outputs fixed for the other dates. Challenge issue-inclusive data with cutoffs one quarter, six hours and one day earlier, a one-hour shift of the CDEC clock convention, ±3% gains and a single +30% change to the last finite reading. Retain all targets unchanged. Use separate common support for each challenge.

## Evidence and decision

A transferable improvement needs lower full and five-day means than both individual estimates, improvement over holding on most matched station starts, and the same mean direction independent of either season or one individual launch. A failure against either component prevents recommending the blend as a general replacement.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Limits and scope

No new fourteen-day hydraulic run is available here. The calendar test is new to this forecast formula, while the original observations were already used for other research.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.
