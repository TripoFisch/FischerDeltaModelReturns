# A survey visit, a river measurement and a channel are different things

Across 30 Bay watershed stations, 1,623 visits produced 2,036 discharge measurements, including 21 assembled from more than one channel. A single visit could contain sixteen discharge measurements. A timestamp alone can erase a channel and a visit identifier alone can erase a changing tide.

## What the USGS report tells us

The [30 station responses](sources.json) contain 4,714 field observations. All 2,036 whole-river discharges match exactly one measurement group by station, visit and UTC time. [Gauge height](matching.json) matches 1,965. Sixty-eight have no height for that visit and three have only a height closer to another measurement. Allowing 15 or 60 minutes recovers none. The archive includes 33 provisional discharges and 694 provisional heights across the full height collection. Of the 2,036 discharge ratings, 526 were poor. An independent check of instrument accuracy would need other observations.

At six stations the [21 simultaneous groups](components.json) tell a consistent volume story. All signed sums are within 0.47% of the field discharge. Only two largest channels, one first row and one last row fall within 1%. The largest signed discrepancy was 100 cubic feet per second. Three signed sums match exactly, ten agree within displayed decimal resolution, and all 21 agree allowing three significant digits. Among [2,015 single-channel groups](precision.json), three differ by more than 5%. Displayed precision and instrument accuracy have different meanings.

The only [opposing flow](opposed.json) at 11274000 combines a ponded branch at −0.96 cubic feet per second with +369 and +5,710 on May 28, 2019. Net and gross totals are 6,078.04 and 6,079.96. Both are near the reported 6,080. The branch velocity rounds to negative zero. The main section is 45.72 m upstream while both other offsets are absent. These readings cannot establish common geometry, momentum exchange, a tidal reversal or salt transport.

[Retaining source identifiers](records.json) preserves all 2,066 channels and 4,714 field rows under changing order, overlap and duplication. The research code blocks conflicting revisions. This is a candidate for a future adapter review. No operating store or model changed.

## Do the shapes improve?

Errors below compare estimated and measured cross-sectional areas at the same time. Each cell is the root mean squared logarithmic ratio, with equal weight per station and equal weight per visit there. Smaller is better. All estimates use supplied measurements, so none is a forecast.

| Input and area method | 2023 | 2024 |
| --- | ---: | ---: |
| Measured discharge with Sturgeon's area law | 0.2820 | 0.3105 |
| Median prior area | 1.2134 | 1.0634 |
| Linear area from measured stage | 0.5008 | 0.4381 |
| Integrated width from measured stage | 0.3544 | 0.4666 |
| Constant width and inferred bed level | 0.4968 | 0.5057 |

[Matched forward surveys](level.json) covered 169 visits at 26 stations and 214 visits at 30. The result persists after omitting each station in turn. Matching earlier reported offsets does not reverse it. Only five and three matched high-stage surveys qualify in each year. Gauge heights do not report a usable vertical datum. Apparent median bed displacement reaches 0.79 m at 11421000 in 2024, but moving the survey section can change this estimate. See [all exclusions and earlier ranges](level-support.json).

[Reverse flow](reverse.json) at Freeport is a useful exception to investigate. Linear stage reduces area error from 0.0367 to 0.0136 on 26 earlier measurements from just three visits. No eligible later reversal exists. Positive and negative observations in the same visit may share a location or tidal phase. No reverse-flow rule qualifies.

The [separate timestamp-order test](hydraulic.json) uses a broader sample of surveys without requiring stage. Only [two earlier groups](hydraulic-support.json) pass the conditional grouping criteria. Combining these and omitting the remaining conflicts raises area error from 0.2906 to 0.2937 in 2023 and from 0.3700 to 0.3766 in 2024. Reversing ingestion and omitting all simultaneous groups also worsen area. Preserve the separate observations for future work. Do not impose summed geometry.

See [methods](methods.md), [replay](reproduce.md) and the [earlier channel identity study](../bay_survey_identity_20261229/README.md).
