# How much of the upstream pulse reaches Colusa and Wilkins Slough?

Sturgeon 2.1.3 research, December 29, 2026. This study follows [the tributary test](../bay_tributary_rain_20261229/README.md) downstream. All results are reconstructions on the research guest. The forecasts have authentic NOAA issue times. Gauge observations and source archive timestamps cannot establish when a live runner would have received each value.

## What the clocks and gauges say

In November 2024 Bend peaked around 1,587 m³/s. Colusa reached about 1,284 some 54 hours later. Wilkins peaked at about 740 another eight hours later. The main river runs 187 km and then another 40.5 km along the [mapped centerline](../../../regions/sf-bay-delta/river.json). Fitting the historical daily changes gave typical delays of just 33 hours and 11.5 hours. The changing crest includes inputs from other channels. It is not a timed experiment following the same water downstream.

At the Colusa and Tisdale weirs the largest reported rates in that storm were 742 and 446 m³/s. Their clocks differ. Adding those two peaks would be misleading. Empty weir readings remain missing. None were treated as a dry bypass.

Cottonwood Creek also illustrates gauge uncertainty. On January 5, 2023 the two California records agreed at about 411 m³/s. The USGS daily record for the same location gave 357. Swapping only the most recent readings from one agency to the other changed the Bend forecast error by less than 3 m³/s across the three winter weather issues. This difference deserves attention but cannot explain the whole forecast error. [Gauge comparison](revisions.json)

## Where the weather matters

November 11 weather guidance assigned about 48 mm of precipitation to Cow Creek through the forecast period. A later estimate from three Daymet pixels indicated roughly 332 mm. Across the three November forecasts, supplying later rain to a simple daily model lowered its error from 151 to 69 m³/s. In the three earlier winter cases, preserving the original forecast totals but borrowing the later timing lowered error from 160 to 115. Getting only the amount right increased it to 164. **These substitutions use hindsight.** They identify where improvement might be possible and do not count as forecasts. [Rain diagnostic](hindsight.json)


## Did the signal travel?

Two of the six supplemental launches had the full measured history required by the original rules. Both are wet events, on January 30 and February 20, 2024. We compared the same 84 daily flows at Bend, Colusa and Wilkins. Smaller errors are better. All figures below use root mean square error in m³/s.

| Approach | First 9 days | All 14 days | Day 14 alone |
|---|---:|---:|---:|
| NOAA deterministic, complete days only | 198.0 | — | — |
| NOAA ensemble mean | 187.2 | 159.1 | 108.9 |
| NOAA mean at Bend, our winter routing downstream | 183.7 | 168.5 | 197.4 |
| NOAA forecasts adjusted where both local estimates agree | 197.2 | 168.3 | 100.1 |
| Independent rain, soil and winter routing | 281.1 | 280.0 | 291.5 |

Holding the last reading gave 392.3 over the full two weeks. A simple rain response gave 454.2. The better local soil and channel representation helped substantially, but missed 18 of 81 high-flow days. NOAA's mean missed none. The day 14 numbers are based on just six gauge days. Supplementing the startup record with earlier reported daily means recovered all six launches without replacing any target measurement. Across 243 matched comparisons with that history, the provider mean still led our routing by 130 to 143 m³/s. The weather comparison covered only three launches.

## What to investigate next

The last measured Keswick release before January 30 was 146 m³/s. Every subsequent scored daily mean was between 442 and 489. In February the start was 487 and the daily release climbed as high as 1,104. As a diagnostic we added the subsequent change in measured release to our independent runoff estimate and routed the result downstream. Its error fell from 280 to 118 m³/s, or 120 with a day of delay. This was **hindsight**. The effect was small or adverse in the older cases. Two issue-time alternatives, extending a recent three-day slope briefly or relaxing toward recent history, gave errors near 280.

Look for archived release plans with verifiable issue times and test them against the held release before changing the river model. Wider forecast bands covered more high flows but lost too much precision. **No model change.**

[All transfer comparisons](transfer-summary.md) · [Original score](results-test.md) · [November](results-dev.md) · [First winter](results-check.md) · [Methods](methods.md) · [Offline replay](reproduce.md) · [Receipts](receipts.json) · [Keswick diagnostic](release-check.json)

