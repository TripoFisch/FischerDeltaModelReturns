# When does the Feather River get hot during high flow?

**The five observed high-flow, hot days at Gridley fell in two short spells.** Days ending June 16–17, 2024 and June 15–17, 2026 had mean temperatures above 20.5°C and discharge above 109.0 m³/s. Of 43 separate forecasts for these five dates, only one caught both conditions. It was issued one day before the end of the 2026 spell.

At Robinson Riffle, 11 measured days exceeded a daily mean of 17.5°C. Forecasts detected only three dates, each no earlier than two days ahead. Five dates were complete, had no quality flags and exceeded the screen by more than 0.3°C. Every forecast missed those five. The [distinct-date audit](distinct.json) followed the initial scoring because many launches share the same observations.

These screens describe measured water conditions during part of the spring and summer spawning period. We have no direct evidence here of fish location, exposure or health. A threshold in this experiment is a reporting choice.

## Does a faster trip through the reach help?

We changed how the forecast heating between two stations responds to flow. A greater discharge should, all else equal, move a parcel through the reach faster. The temperature at the source, where the water enters the channel, can also change.

Period | Last reading | Previous prediction | Selected change | Previous on day 14 | Change on day 14
---|---:|---:|---:|---:|---:
2024 | 1.053 | 0.759 | 0.779 | 0.819 | 0.851
2026 | 0.895 | 0.651 | 0.660 | 0.838 | 0.861

These are root mean square errors in °C at Bend and Gridley. Smaller is better. The straightforward physical adjustments hurt both periods. Supplying issued NOAA flow to the Gridley calculation reduced error on the 21 comparable days in 2026 from 0.677 to 0.541°C with inverse-flow scaling. Holding the latest reading was better at 0.488°C. An observation gap removed a whole launch. None of this compares water temperature against a competing water temperature model.

## Can we trust the forecast ranges?

The selected timing adjustment gave a nominal 80% temperature range covering 77% of all 2026 observations at nine stations but only 53% on day 14. Centering previous errors on the forecast reached 72% on day 14, yet its interval score deteriorated in 2024. A day 14 range that misses nearly half the observations cannot support dependable warnings.

**Decision** — retain the previous behavior. Investigate what changed upstream and at the outlet near the two June spells. Diagnose source heat and discharge independently before revising travel time. Do not interpret five observed dates as 43 independent events.

[All comparisons](comparison.md) · [Protocol](design.md) · [Methods and limitations](methods.md) · [Reproduction](reproduce.md) · [Receipts](receipts.json)

