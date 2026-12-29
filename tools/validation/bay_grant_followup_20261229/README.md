# Why Grant Line Canal keeps changing direction

**The western gauge is close to the forebay intake. The seasonal agricultural barrier is at the other end of the canal.** A simple gate rule at this meter would put the control in the wrong place. [The operating record](operations.md) identifies the structures, the available daily reports and the missing hourly records.

The [previous study](../bay_reaches_20261229/others-events-sites.csv) missed 210 of 515 measured turns in its selected forecast windows. Here we ask a different question using entire calendar blocks. We retain the small turns and measure how much water they represent.

## How much water moves in brief reversals?

[Matched measurements](patterns.json) at the canal, Bacon Island and Middle River give the following results. A short excursion starts at one turn and returns within an hour. One excursion can involve two turns. We count the water passing the canal sensor in either direction.

| Month | Sign changes | Short excursions | Share of total unsigned volume in short excursions | Negative share of all volume |
| --- | ---: | ---: | ---: | ---: |
| July 2022 | 117 | 0 | 0% | 54.31% |
| July 2023 | 102 | 14 | 0.073% | 9.25% |
| July 2024 | 195 | 40 | 0.68% | 34.33% |
| July 2026 | 204 | 47 | 1.71% | 43.71% |
| November 2026 | 125 | 11 | 0.089% | 32.68% |

The operator documented release of six flaps to tidal operation in June 2022. July 2022 had no brief excursions. In 2026 the canal's negative share rose by 11.03 percentage points from November to July. Subtract the same change at Bacon Island and only +1.49 points remain. Subtract the change at Middle River and the answer is −1.87. The measured variation does not identify a single operating cause.

Time alignment mattered more than allowing a different response in each flow direction. Across twelve monthly checks the [Bacon Island reconstruction](responses.json) improved from 62.74 to 38.14 m³/s when we used an earlier reading selected from the training period. Separate slopes without a delay gave 62.01. These fits use a neighboring gauge during the test, so they cannot establish 14-day forecast accuracy.

## What did the daily operations explain?

[July 2024 daily mean flow](exports.json) had 16.15 m³/s root mean square error using the first fortnight's average, 16.14 using daily state pumping and 16.15 using daily forebay intake. Applying July's intake relationship unchanged to August gave 14.47 against the fixed 14.22. Learning a new local relationship from August's first fortnight gave 4.96 against 6.18. The apparent benefit did not transfer. These daily totals were reported later.

## Can we anticipate the next hour?

We kept the last 15 minutes of reports out of every primary forecast and scored at each quarter hour in the last two weeks of each month. The first two weeks supplied the fit. These are reconstructions with revised records and no comparable issued competitor.

| One-hour root mean square error in m³/s | Hold | Local history | Add Bacon Island, Byron and Middle River |
| --- | ---: | ---: | ---: |
| July 2026 | 65.17 | 54.46 | 37.61 |
| November 2026 | 65.11 | 48.99 | 59.73 |
| Mean of 12 month scores | 63.34 | 46.08 | 31.01 |

The [first network](notice.json) needed the Delta-Mendota gauge, which had no July 2026 readings. The [smaller network](bypass.json) allowed all 12 tests. It reduced flow error against local history in 11, but passed both error and reversal requirements in just three. The old 90-minute matching rule can reward a stale reading when the whole forecast plus reporting delay spans 75 minutes. In November holding scored zero missed and zero false turns at that tolerance. Tightening to 15 minutes exposed 57 of each.

**Keep the public model unchanged.** The smaller network deserves a fresh test across a documented change in gate or intake operation. Check true lead, missed and false turns, and transported volume separately. A real pulse can be important locally even if it contributes little to monthly volume. The available gauges do not establish conditions for individual fish.

[Methods](methods.md) · [Station coverage](checks.json) · [Replay](reproduce.md)
