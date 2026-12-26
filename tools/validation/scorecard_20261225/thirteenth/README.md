# Sturgeon · Storm barriers, deep currents and the shoreline · 25 December 2026

Rotterdam passed the historical replay checks. A separate winter test exposed a weakness in the high-flow rule. Benicia’s revised current reversed but took away too much salt. Moving the Keansburg probe almost 900 metres closer to the gauge left most of the surge error intact.

## Decisions

| Scorecard row | What changed | Decision |
| --- | --- | --- |
| Amber · Rotterdam | Peak timing improved across 237 tides. Peak error fell in both reserved periods. | Promote for the 19 historical periods only. |
| Amber · Benicia | Friction reduced the false rebound and weakened the main peak. | Keep the previous replay. |
| Amber · Hurricane Sandy | The new channel probe was 29 m from the gauge. Its peak was 34 cm low. | Keep the previous storm model. |

The scorecard stays at 18 green, 8 amber and 0 red. Live forecast physics and forcing are unchanged. Promotion selects the default historical replay for this review. The [protocol](protocol.md) preceded the trials and the [selection](selection.md) preceded both Dutch validation runs. California’s two reserved periods remain unopened.

Errors are root mean square errors (RMSE) unless labeled mean absolute error (MAE). The [methods](methods.md) describe the data, conservation checks and limitations. The earlier [salt and storm review](../twelfth/README.md) provides the controls.

## Rotterdam · Salt after reopening

The model now connects the Hartel Canal to the Oude Maas and follows the two storm barriers during [Storm Pia](https://waterberichtgeving.rws.nl/data/579-25-sr101_stormvloedrapport_pia_met_bijlagen.pdf#page=26). It also changes how far the current spreads salt along the channel when the estuary starts unusually fresh. Of 76 comparisons, it beat the original in all 76 and the previous replay in 52.

| Lekhaven | Previous | Promoted |
| --- | --- | --- |
| Deep chloride RMSE · 21,781 pairs | 739 mg/L | 714 mg/L |
| Peak MAE · 237 tides | 1,144 mg/L | 1,106 mg/L |
| Timing MAE | 111.0 min | 106.4 min |
| April 2024 test · peak MAE | 1,307 mg/L | 1,279 mg/L |
| December 2025 test · peak MAE | 1,549 mg/L | 1,410 mg/L |
| After reopening · five peaks | 52.3 mg/L | 28.2 mg/L |
| After reopening · timing MAE | 128 min | 124 min |

The level difference between the seaward Maeslant gauge and Maassluis changed sign at 01:00 UTC on 22 December 2023. The previous replay gave 23:40 the night before. The promoted replay matched 01:00 and reduced the 12-hour head error from 57 to 20 cm. The salt response remains weak. The first two complete tides peaked at 57 and 56 mg/L against 92 and 146 observed. The four-minute mean timing gain is smaller than the ten-minute sampling interval. Across all 13 Pia tides the timing error rose from 155 to 157 minutes.

Across the full set, 215 peaks were too low. December 2025 timing slipped from 81 to 88 minutes. Neither reserved period triggered the high-flow rule. We therefore checked four additional winter periods separately, without changing the selection. In the one that triggered it, February 2024, deep error rose from 214 to 250 mg/L. The next test should replace the abrupt high-flow switch with a continuous response to freshwater discharge and tidal exchange. Lake 658 whitefish recovery remains unresolved.

## Benicia · When the deep current turns

The simulated bottom current stayed inland at the western face of the bridge cell during the measured flush on 14 February 2024. Additional friction between opposing currents produced a short seaward reversal around 16:15 UTC. The last six hours improved by 43%, but the largest modeled reading shifted to 23:45 UTC. The [USGS station](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) measures conductivity at two heights. The reversal is a model result.

| Deep conductivity | Previous | Trial |
| --- | --- | --- |
| At 15:00 UTC · 10,500 measured | 6,743 µS/cm | 4,292 µS/cm |
| At 23:45 UTC · 313 measured | 6,669 µS/cm | 5,037 µS/cm |
| Last six hours · RMSE | 3,098 µS/cm | 1,767 µS/cm |
| Ebb and flood subsets | 2,060 and 1,408 µS/cm | 2,024 and 1,484 µS/cm |
| Last five days · RMSE | 1,670 µS/cm | 1,696 µS/cm |
| All 19 periods · 25,416 pairs | 7,320 µS/cm | 8,024 µS/cm |

The friction trial beat the original model in 60 of 60 comparisons and the previous replay in only 13. Combining friction with moving layers at the sill cut the last six-hour error to 1,202 µS/cm but raised pooled error to 9,131 µS/cm. Before further tuning, check current profiles across the sill and the deeper section at the bridge. Port Chicago levels remain a separate benchmark.

## Raritan Bay · The Keansburg tide gate

We re-ran the 233 and 372 m storm models and used their offshore water levels to drive a finer shoreline grid. The finest cells were 47 by 41 m. We compared the original offshore location and the channel near the [USGS gauge](https://pubs.usgs.gov/wdr/WDR-NJ-03-1/pdf/WDR03.Vol1.pdf#page=199) within the same simulation.

| Keansburg during Sandy | Offshore | Near gate |
| --- | --- | --- |
| Distance to gauge | About 896 m | 29 m |
| Peak · 4.206 m observed | 3.879 m | 3.864 m |
| Paired RMSE · 201 readings | 0.144 m | 0.142 m |

The channel crest arrived 12 minutes early. South Amboy peaked 25 cm higher than Keansburg. The gauges put it 12 cm lower. The digital record lacks 220 of 421 Keansburg readings. We kept the published crest separate from the incomplete series.

The same shoreline also missed the December 2022 crest by 18 minutes and overpredicted the January 2024 crest by 15 cm. The 2018 terrain cannot establish the exact shape of the 2012 inlet. The next test needs wave energy through the shallow approach and a check on the pre-storm inlet and flood defenses.

## Reproduce the review

Run `python verify13.py` in this folder for the offline checks. It recomputes the decisions from [archived results](evidence/) with the Python standard library. For the numerical runs use the matching source revision, native Python extension, inputs and commands in [methods](methods.md).

The review contains 146 primary Dutch and 79 California period runs, 12 additional winter runs on four usable periods, four parent storm replays and nine nested shoreline runs. The [decision record](evidence/decisions.json) includes failures. All 36 original controls matched the previous review. We also repeated the selected Dutch runs, both complete California trials and the reserved comparisons in separate output folders.
