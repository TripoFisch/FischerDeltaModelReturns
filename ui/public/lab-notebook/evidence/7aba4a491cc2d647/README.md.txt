# Where the salt and flow estimates miss in the Bay–Delta

December 29, 2026 · Four waterways, six historical starts and two physical laboratories

**The strongest regional improvement came from estimating what a gauge would read. The physical transport changes still lost ground across the region.** We kept the operational model unchanged. All results below are research comparisons on previously studied dates.

## What changed across the watershed?

Each conductivity result is the average of the root mean squared errors at individual stations for individual start dates. Lower is better. Electrical conductivity in µS/cm is the measured indicator of salt. A win counts one location and one start, regardless of how large the difference was. Locations with a missing last measurement can still have a valid error against later observations.

| Method | Regional error, 233 periods | Wins over last reading, 231 | Error at the 21 DSM2 matches | Wins over DSM2 | Error at the 15 better matched positions | Wins there |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| DSM2 QUAL | — | — | 859.41 | — | 616.17 | — |
| Sturgeon reference | 433.93 | 96 | 853.08 | 14 | 607.94 | 10 |
| Exchange between neighboring cells | 434.00 | 96 | 849.07 | 15 | 610.82 | 10 |
| Exchange over a quarter excursion at 10 m | 454.58 | 92 | 873.76 | 14 | 690.21 | 9 |
| Local gauge estimate with five-day decay | 394.49 | 113 | 731.91 | 18 | 575.23 | 12 |
| Gauge estimate requiring three earlier cycles to agree, then decaying | 398.41 | 110 | 777.50 | 17 | 569.58 | 12 |
| Same agreement rule with eight sensors left unadjusted | 411.35 | 106 | 853.08 | 14 | 607.94 | 10 |

The last three rows use the unchanged Sturgeon water. The extra wins against DSM2 vanished when we removed the local adjustment at eight previously excluded sensors. The five-day decay beat DSM2 in 18 of 21 comparisons through day five, with errors of 626.80 versus 860.91 µS/cm. On day 14 its regional error was 426.83 against the reference at 434.73, beating a held reading in 120 of 218 available cases. Across the whole run the same method increased error by more than 5% in 15 station periods and 47 weekly windows. The previous experimental gauge method had a higher regional error of 424.57 but won all 21 competitor comparisons.

The [paired summaries](run-audit.csv) cover 43 sites. The [DSM2 comparison](levels-matched.csv) covers the three matching starts at seven nominal sites. Port Chicago and Prisoners Point have uncertain spatial matches, leaving five sites for the stricter comparison. These are reconstructed historical conditions, with five 336-hour runs and one 332-hour run. They do not establish live forecast skill. The shared control predates a separate experimental hydraulic result of 431.81 µS/cm. We did not combine the experiments.

## What the four waterways taught us

* **[Grant Line Canal](../bay_grant_followup_20261229/README.md)** — The flow meter and seasonal agricultural barrier sit at opposite ends. Using nearby gauges reduced one-hour error from 46.08 to 31.01 m³/s overall but failed in November. In the [extended test](flow-summary.csv), letting stored water return on two time scales reduced the existing estimate’s error from 31.923 to 31.791 m³/s. It still missed 210 of 515 reversals. Across 11 gauges the change was 87.786 to 87.743. There was no matched DSM2 discharge comparison.
* **[Port Chicago](source-errors.csv)** — On all three paired dates both models were too fresh. The mean error in successive 25-hour blocks accounted for 76–86% of the squared error. Allowing [two-way exchange](physical-summary.csv) at a 10 m assumed depth cut the nominal error from 2,458 to 2,239 µS/cm and the surveyed-location error from 3,609 to 3,204. Both improved on every start. There were 38 regional losses over 5%. [Constraining exchange](throat-summary.csv) at junctions or in strong throughflow still left a regional loss.
* **[Sherman Lake](../bay_sherman_followup_20261229/README.md)** — The inferred marsh edges had less effect on net passage than refining the numerical grid. Changing the width of the moving water in the open lake delayed passage by 0.56 hours for the 1,560 m interpretation. Other imagery classifications gave zero to 2.18 hours. All 396 routing trials conserved the source volume within a relative difference of 2.3 × 10⁻¹⁴. The field width remains unresolved.
* **[Discovery Bay](../../../docs/lab-notebook/entries/discovery-followup-memory-20261229.json)** — Using the salt error that Victoria Island and West Canal shared in two earlier periods reduced nearby error from 75.77 to 54.56 µS/cm. All 12 changed periods improved, six at stations that contributed no observations to the correction. Across the region the change was 433.93 to 431.56, with 101 wins over holding and still 14 over DSM2. Wider application damaged other stations. A 232 m gap in surveyed geometry still limits the eastern inlet calculation.

## Physical model checks

The [Dutch tidal flume](memory-aggregate.csv) gave us 35 distinct physical experiments and two computational grids. Allowing turbulent mixing to adjust gradually improved the distance the salt front traveled in 30 of 32 measured swings on each grid. It missed the inland limit by more than the density control. The [bed-current study](reversal-overview.csv) showed why we need separate measurements of speed and mixing. Driving turbulence with the bottom speed and the same bulk roughness scale raised inland limit error from 3.19 to 24.54 km on the finer grid.

In [Fischer’s rough-bank experiments](../bay_sherman_followup_20261229/README.md), a steady approximation to exchange with slow water improved the arrival curve in all six pulse series. The mean distance between cumulative arrival curves fell from 1.80 to 1.15 seconds. Parts of the velocity estimate came from tracer data. Neither laboratory supplies a transferable Bay coefficient.

See [the method, public sources, case receipts and rerun instructions](reproduce.md). No operational settings changed.
