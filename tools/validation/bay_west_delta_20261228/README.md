# Where the western Delta salt forecast improved

December 28, 2026 · Local research after Sturgeon 2.1.3

**Keep both western supply routes, measure Emmaton on the side channel and correct Franks Tract only when all three nearby meters agree.** These are the next research starting point in [west_start.py](west_start.py). The existing regional configuration, website and issued forecasts remain unchanged.

The changes cut average error by **1.19%** across the Delta when every supported station and start has the same weight. The typical change was close to zero. Forty of 233 comparisons improved by more than 1%. One got worse by more than 1%. We still beat holding the last reading in just **95 of 231** comparisons, up from 94. There was no change in the full-run count at the eight gauges excluded from starting corrections, 23 of 48. Week two improved there from 21 to 23. No comparable DSM2 conductivity forecast was available for these same starts and target times.

[All 43 stations, five areas and seven lead ranges](matched.md) · [How to repeat the work](reproduce.md) · [Input receipts](receipts.json)

![Percent change in full-run error for every gauge and start, with wins over holding the last reading](performance.png)

## How close to the measurements?

Electrical conductivity is our indicator of salt. The table shows median root mean square errors in µS/cm across six historical runs. The change column uses each paired run first. It need not equal the percentage difference between the two displayed medians. A lower error wins.

| Gauge | Prior research model | Revised | Median change | Runs improved | Wins over holding |
|---|---:|---:|---:|---:|---:|
| Dutch Slough | 190.45 | 164.00 | −7.69% | 6/6 | 1/6 |
| Emmaton | 1,074.99 | 913.30 | −15.46% | 6/6 | 2/6 |
| Bacon Island | 98.65 | 94.36 | −1.82% | 6/6 | 1/6 |
| Holland Cut | 101.79 | 95.46 | −1.38% | 6/6 | 3/6 |

There are 127 smaller errors, 41 larger ones and 65 effectively unchanged on 233 supported pairs. We had enough readings for at least one comparison at 42 gauges. Montezuma Slough at Beldon Landing lacked support on every start. Grant Line Canal East on Oct 3 and OH4 on Nov 2 lacked recent readings for the holding comparison.

### What got worse

Rio Vista Bridge in August had the largest full-run increase, 2.24%. Its error rose 4.81% on days 6–10. The largest day-14 increase was 3.98% at Emmaton on November 19. That final day contains only 20 forecast hours in this archive. Suisun and the west worsened 0.01% on average. The western interior improved 3.98%. See the [paired changes and every holding reversal](joint-checks.json). Dropping any one start leaves an average reduction of 0.95–1.32%. These repeated windows do not establish skill in a new season.

## Follow the water first

![Mapped inputs and terrain near Dutch Slough and Emmaton](channels.png)

The background uses the [DWR Delta elevation grid](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d). [Gauge locations](locations.json) and [cross sections](transect.json) describe the map. Elevation alone cannot establish whether a leveed area floods.

**Dutch Slough.** The [Big Break shoreline](https://www.ebparks.org/parks/big-break) includes tidal sloughs and marsh. The local [restoration history](https://water.ca.gov/News/News-Releases/2021/Nov-21/DWR-Completes-First-Phase-of-Dutch-Slough-Tidal-Restoration-Project) also cautions against treating the area as a straight channel. In the model, both routes were already open. The pre-run gauge correction reached narrow channel 275 but skipped the broad path through 215 and 260. The [signed transport ledger](delivery.json) puts 80.7–83.5% of the water entering 274 from its western junction on the latter route. This is a modeled share of gross inflow from that end. The other end also supplies water. Applying the same correction along both routes helped five starts. The existing quality check skipped August. Replacing the narrow route in the correction lost the extra win against holding. [Both routes and sensitivity](dutch-decision.json).

**Emmaton.** The old comparison read the fully mixed junction. The gauge projects 270.4 modeled metres upstream, about 127 m off the mapped axis. Sampling that channel changes which water we compare. It leaves transported salt and water unchanged. The median error in the strength of the principal lunar tide fell from 596 to 392 µS/cm in the combined run. Peaks still came about 1.62 hours early, previously 1.77. The bed at the mapped bank instrument is near −5.76 m NAVD88. The deepest part nearby is below −13 m. A single cross-section average cannot resolve how freshwater along the bank and saltier water in the deep channel move past one another. [Tidal fits](joint-tide.json) and [position sensitivity](emmaton-tide.json).

**August.** Transport began at zero on August 4, fifteen days before the first test. A network estimate from 33 prior gauges cut August Bacon Island error from 84.20 to 34.09 and Holland Cut from 106.41 to 23.70. Across all starts it made 66 full-run comparisons more than 5% worse. A uniform start made 38 that much worse despite beating holding in 98 comparisons. [Reject both](start-decision.json).

The prior-tide update left Franks Tract at 146.09 µS/cm. The previous 25 hours of readings averaged 348.83 at Dutch Slough, 316.04 at False River and 257.19 at Holland Cut. The model was too fresh at all three. Moving only the pool to the nearest measured edge, 257.19, improved August Bacon Island from 84.20 to 72.81 and Holland Cut from 106.41 to 94.42. The rule can move in either direction. It left all five later starts alone. The additional inventory is recorded separately. The pool can legitimately lag its surroundings, and we have no interior measurement proving its true value. This addresses an August symptom, with just one activation. The cause of the original deficit remains uncertain. [August inventory](aug19-bounded.json).

## Did we move the watershed forward?

The revised start also passed when Liberty Island, Turner Cut and Mossdale were initialized in both arms. Both focus gauges improved six times. The comparison with holding moved from 95 to 96 of 231 on that background. Hood lacked one confirming measurement. Its existing requirement remained in force. This is a different experimental configuration from the main 94 to 95 comparison. [Additional river starts](background-checks.json).

The earlier control is the [Franks Tract prior-tide candidate](../bay_franks_20261228/README.md). All six dates have been examined before. The previous starts, reconstructed inputs and observation sets match within each comparison. We used information through issue only for corrections. Forcing in these historical runs can include reconstructed later conditions. These results establish neither issued forecast performance nor accuracy for fish, other substances, currents or other regions. The protected reserve was left untouched.

**Where to look next.** A difference in the average level explained most of the remaining squared error in 185 out of 233 comparisons using 25-hour blocks, and 188 using 24 hours. The median 25-hour share was 85%. At Bacon Island it was 99% and at Middle River 97%. Check the balance of salt entering, leaving and remaining in the connected Delta first. At Threemile Slough and Rio Vista Bridge the equivalent shares were only 28% and 36%. Neither gauge beat holding on any start. There, test the timing and magnitude of reversals across connected reaches, including the bank and deeper channel at Emmaton. [Every decomposition](means.json).

