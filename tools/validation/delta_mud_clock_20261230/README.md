# Are the fast changes in sediment arriving at the right time?

The largest timing miss was at Turner Cut. A tide repeating every 12 hours 25 minutes in the computed flow led the gauge by 81 to 99 minutes on **all seven** replays. The simulation also exaggerated this part of the motion. At Holland Cut the model captured every eligible flow turn within 90 minutes. Even there, the changes in simulated sediment made the average error worse against the optical proxy. A single clock correction cannot address both sites.

## What was actually measured?

These are the open August 19, September 3 and 18, October 3 and 18 and November 2 and 19, 2026 replays. We used the local channel flow from Sturgeon, an average over the five minutes ending at each observation time. The configured gauge distance fixes the interpolation between channel end flows. The model sediment is the channel mean. The last three periods have the needed incoming sediment data. No such data were invented for August through early October.

California's [CDEC archive](https://cdec.water.ca.gov/) measures cloudiness electronically. Sensor 27 reports NTU at Rio Vista and Mallard Island. Sensor 221 reports FNU at Holland Cut, Old River and Turner Cut. Sensor 20 reports discharge in cubic feet per second at the latter three sites. Negative flow is valid. We remove missing codes before converting to cubic metres per second. CDEC timestamps use UTC minus eight hours throughout. Unflagged, exact quarter-hours only. We use the existing regional optical relations for estimated sediment concentrations. No relation was fit here. The prior [direct sample study](../delta_ssc_field_20261230/README.md) explains why the distinction matters.

| Record vintage | Measured turbidity quarters after start | Measured flow quarters after start | Optical tests with enough data | Clock wins | Sediment blocks | Pairs inside blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pinned archive | 15,471 | 6,066 | 7 | 0 | 90 | 8,969 |
| CDEC historical retrieval | 42,852 | 27,717 | 31 | 1 | 169 | 16,868 |

Keep each archive separate. The 16,509 overlapping turbidity readings and 6,429 overlapping flow readings including lookback agree within absolute and relative tolerances of 0.00001. These are overlapping observations from the same source. Missing, rejected and sparse support remain visible in [report.json](report.json). Retrospective availability cannot establish that any particular observation was available at issue time. Later corrections remain possible.

## Does replaying the previous tide help?

For each lead, match the preceding 24 hours 50 minutes of measured turbidity by phase. Compare against holding the latest observation and holding the preceding 25-hour average. Each model sees the same quarters. Wins require lower mean absolute error and root mean square error against both controls on the applicable interval. The historical trace won at Rio Vista on August 19 only. It won 3 of 31 first weeks, 0 of 31 second weeks. No station passed the [registered rule](plan.md). The last replay ends four hours short of 14 days. Quarters in a tidal sequence depend on each other, so those 40,929 paired readings do not represent 40,929 independent experiments.

| Station | Testable starts | Matched optical quarters | Repeat RMSE | Latest RMSE | Average RMSE | Flow turns within 90 min | Time of 12 h 25 m flow component |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Rio Vista | 7 | 9,332 | 1.505 NTU | 0.985 | 0.970 | No sensor 20 | — |
| Mallard Island | 7 | 9,333 | 4.401 NTU | 4.354 | 4.295 | No sensor 20 | — |
| Holland Cut | 7 | 9,117 | 0.989 FNU | 0.528 | 0.579 | 371 / 371 | 15 min early |
| Old River at Highway 4 | 4 | 5,272 | 0.804 FNU | 0.757 | 0.794 | 179 / 217 | 23 min early |
| Turner Cut | 6 | 7,875 | 1.483 FNU | 1.138 | 1.137 | 167 / 338 | 86 min early |

All values in this table use the separate historical retrieval. Errors are medians across eligible starts at each station. Each raw optical comparison stays in its own units. Reversals require two same-sign quarters either side and no gaps throughout the comparison window. Pair nearest candidates first and use each only once, ignoring polarity. The denominator counts observed reversals with sufficient context. This measures capture of observed turns. Spurious simulated turns can exist even at 100% capture.

## Why did Turner Cut miss so many turns?

The wider context and fixed-frequency checks are **exploratory**. They do not change the preceding one-to-one comparisons. On complete three-hour windows on both sides we counted 334 observed turns and 337 simulated turns at Turner Cut. For 128 observed turns, the nearest simulated turn was over 90 and at most 180 minutes away. Only one had no turn within three hours. Proximity can count the same modeled turn twice. Old River had 30 of 196 observed turns with no modeled turn within three hours, all during the first four periods. Holland Cut had none missing among 368.

For the directional check, subtract the sample mean of each paired flow series and project it onto one fixed 745-minute cycle. The shortest signed phase difference uses positive values for later arrival in the model. A negative value means the simulated component arrived earlier. This estimates one component of a finite, sometimes gapped series. It cannot identify individual constituent amplitudes without interference or establish that a particular individual reversal was missed by that amount. Across starts the median amplitudes at Turner Cut were 73.2 simulated and 50.0 measured m³/s. No phase shift was applied.

How much could the configured sampling distance matter? Turner Cut's hydraulic channel 172 has a 1,571-foot location for temperature and sediment and a 1,270-foot location for conductivity. Using the other existing position changes the estimated lag by at most 0.67 minute. Even moving to either end of the channel changes it by at most 4.76 minutes, and every projection still leads the gauge by at least 77 minutes. Check the modeled pathway, local storage and actual instrument location before concluding why the timing differs.

## Is the sediment error mostly in the average?

Split the supported replays into 100-quarter blocks starting at the first lead after issue. A block needs 90 paired quarters. On each accepted block, squared error equals the number of pairs times the squared mean difference plus the sum of squared deviations from that difference. The comparison control holds the model's own block average over exactly those pairs. It uses future model values and availability, so it is a diagnostic only.

| Station | Supported starts | Blocks | Mean difference share of squared error | Change in squared error when modeled swings are included | Root mean square error, mg/L proxy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rio Vista | 3 | 39 | 76.1% | −0.6% | 4.52 |
| Mallard Island | 3 | 39 | 40.9% | +0.5% | 4.87 |
| Holland Cut | 3 | 37 | 69.3% | +41.5% | 3.03 |
| Old River at Highway 4 | 2 | 17 | 28.7% | −0.8% | 10.21 |
| Turner Cut | 3 | 37 | 91.3% | +1.0% | 5.16 |

Medians across supported starts per site, historical retrieval only. Positive changes in this table indicate more error. The machine-readable gain has the opposite sign. The changes helped on 6 of 14 site-periods, 5 of 13 early halves and 6 of 14 late halves. Overall, across site-periods the median mean-difference share was 62.9%. Error was lower within 90 minutes of a simulated turn on 9 of 14 site-periods, 7 of 13 early halves and 6 of 14 late halves. Those comparisons do not identify a cause. At Holland Cut, modeled changes increased squared error 63.6%, 19.3% and 41.5% in chronological order. Check local sediment exchange, the material entering the reach and point sampling before changing a tide clock. Keep all current settings.

## Reproduce

Run in the team's existing Python environment with the frozen seven water caches documented in the [operated quality study](../delta_quality_paths_20261230/) and [September extension](../delta_bed_heat_20261230/). The cache reader verifies digests against the local water log and regional inputs. Only load trusted, locally generated solver caches. A public sample metadata check using [USGS parameter 80154](https://api.waterdata.usgs.gov/samples-data/results/fullphyschem?boundingBox=-122.3,37.65,-121.15,38.65&usgsPCode=80154&activityStartDateLower=2025-01-01&activityStartDateUpper=2026-11-01) returned latest samples at all [five locations](../delta_ssc_field_20261230/sites.md) in 2025. The CSV digest was `a5262f87ffed7d286ecc9a4049731602d964029e4048e5cdb4bfc99e3c9d8140`. The earlier November study covers the later replays. No direct suspended sediment result is claimed.

Set `W` to the private hydraulic case collection, `SEPT` to the September 18 case, `REF` to the frozen CDEC archive and `OUT` to an empty scratch directory. The separate CDEC retrieval uses recorded public URLs and checks exact source hashes. In a network-enabled isolated worker without access to the private cases, run only `restore.py`. If the vintage is no longer public, the original cached bytes are required. The other commands run offline from this directory.

```sh
python restore.py "$OUT"
python check_clock.py
for date in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
    python extract_clock.py "$W" "$SEPT" "$OUT" "$date"
    python bounds.py "$W" "$SEPT" "$OUT" "$date"
done
python analyze.py "$REF" "$OUT" "$OUT/report.json"
cmp report.json "$OUT/report.json"
python summarize.py
```

[Endpoint checks](bounds.json) collect the seven per-date files generated by `bounds.py`. [Report](report.json) retains every site-period, both source vintages, quality and rejection counts, acquisition receipts, hydraulic hashes, and the separate outcomes for first and second halves. The mass-balance check reproduced the prior simulations with relative closure error below four parts per billion. That checks numerical accounting only.
