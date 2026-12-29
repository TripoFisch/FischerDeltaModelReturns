# Is a forecast’s final level anomaly useful after its last hour?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-handoff-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Persisting the final level discrepancy of an archived forecast hurts the following days.

## Question

Can SFBOFS guide the Bay extension beyond hour 48 without using any later measurement?

## Method

Clearly separate the archived-cycle test from historical emulation of availability. Keep the 16 available 09 UTC forecast files and require an identical timestamp and station name. Check first-file and subsequent coordinates, epoch and finite levels. Keep the 500 m nominal and fully wet station panels. Use the same 2022 56-line astronomical tide and the unmodified 72-hour local pre-issue offset. Use the published time stamp of the SFBOFS file as a receipt check and report any forecasts posted after analysis time.

Use only changes in the published level relative to the cycle’s own zero hour because the absolute forecast datum is uncertain. Subtract the astronomical change for that station. Add the mean of the last 25 hourly change differences to the historical level prediction after hour 48. Alternative one relaxes that adjustment over 36 hours instead of carrying it indefinitely. Alternative two differences the final and first 12 hours’ mean anomalies, ignoring the zero hour entirely, then relaxes this difference over 36 hours. Never recenter the offset using target readings.

Score only the extension beyond 48 hours. Show separate RMSE, centered RMSE, MAE and bias on hours 49–168, 169–336, 313–336 and the whole extension. Show zero handoff and the existing isolated 15-term extension as controls. Keep a separate first-of-each-15-day subset with no overlap. All earlier candidate choices remain unchanged.

## Measured

Require at least ten cycles, no station errors worse by over 5% in any band, a 1% extension and second-week gain, no last-day regression, and a positive non-overlapping result versus the unchanged 56-line method on both geographic panels. A handoff cannot claim better forecast performance on the hours it reuses. Keep it diagnostic until a second independent season is tested.

## Results

On ten December launches the mean error from hours 49 to 336 is 10.09 cm with the standalone tide. Carrying the final offset gives 13.97 cm. Relaxing it gives 10.52 cm.

Using the first and last archived values gives 9.72 cm. Its spaced comparison contains only one launch. The original 15-term control gives 12.53 cm.

## Physics

Differences of levels within one forecast file avoid an unknown constant geoid offset. A transient discrepancy should not persist by default.

## Prediction

The dates overlap. The final variant has insufficient independent support, and after hour 48 no matching SFBOFS forecast is claimed.

## Decision

Reject a lasting offset and require more independent launches before adopting a transition rule.

## Limitations

Archive coverage is sparse, launches overlap and the coefficient fit uses measured tide series rather than hydrodynamic model fields. This study cannot establish an operational issue-time improvement.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject a lasting offset and require more independent launches before adopting a transition rule.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-handoff-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-handoff-20261229.json)
