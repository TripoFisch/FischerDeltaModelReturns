# Does a five-day transition improve salt forecasts on different calendars?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-transfer-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The five-day transition lowered average conductivity error on both later calendars. The benefit depended on the date and which other estimate was used.

## Question

Can the previously frozen transition beat the earlier station forecasts and holding in a different year?

## Method

Rebuild the two previously frozen components. One restores a seven-day tide from an earlier week with a five-day fading offset and half the change in astronomical response including tidal interactions. The other gives the longer tide less weight as residual variation grows. Use its established 28-day detailed and 21-day variance windows with their original fallback to simpler shorter histories. Do not authorize a short history by slicing a truncated array. Always preserve the original time slots.

Start with the recent restoration and give it weight exp(−hours / 120) against the longer control. Compare waiting 120 hours before starting the transition, a hard switch at 120 hours, the reverse association, a constant half, a one-day decay and retaining either component. Evaluate first five days, next nine, whole period, week two and last day. Compare Port Chicago, the other seven focal gauges including Emmaton and the remaining gauges separately. Check year, season, individual launch, omission of one date and station, and matched holding.

Reproduce the 2017 and 2018 endpoints, controls and combination scores first. Keep all outputs fixed for the other dates. Challenge issue-inclusive data with cutoffs one quarter, six hours and one day earlier, a one-hour shift of the CDEC clock convention, ±3% gains and a single +30% change to the last finite reading. Retain all targets unchanged. Use separate common support for each challenge.

## Measured

A transferable improvement needs lower full and five-day means than both individual estimates, improvement over holding on most matched station starts, and the same mean direction independent of either season or one individual launch. A failure against either component prevents recommending the blend as a general replacement.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

Mean full-window RMS across 106 station starts in 2022–23 was 290.85 µS/cm against 309.02 for longer history, 295.15 for the recent correction and 364.89 for holding. Across 132 starts in 2026, the errors were 426.91, 446.52, 438.76 and 610.80, respectively.

On the first five days the transition gave 154.16 versus 183.76 and 168.01 on 110 calendar starts. It gave 399.64 versus 422.33 and 414.86 on 129 recent starts. On day fourteen, the direct weekly tide beat the transition in both sets.

The transition beat the longer estimate at only 48 of 106 and 63 of 132 full-window starts. It was over 5% worse at 37 and 36. Omitting the September 2023 start left it 22.30 worse on average than the recent component. Omitting September 3 in the 2026 group left it 7.10 worse.

A one-day earlier cutoff changed regional error from 290.85 to 276.30 and 426.91 to 457.18. Raising the final reading by 30% raised the respective errors to 370.96 and 508.64. A one-hour shift changed the regional means by under 0.1.

## Physics

The transition addresses starting salt level and periodic local change. It does not model upstream delivery or conserve salt along channels.

## Prediction

Transfer reduced average error against the two components and holding. A direct seven-day tide gave 271.01 in the earlier calendar test, better than the transition over the full period.

## Decision

Keep the blend as an experimental short-lead reference. The loss of benefit when an individual date is omitted fails the general replacement test.

## Limitations

No new fourteen-day hydraulic run is available here. The calendar test is new to this forecast formula, while the original observations were already used for other research.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Keep the blend as an experimental short-lead reference. The loss of benefit when an individual date is omitted fails the general replacement test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-transfer-20261229.json)
