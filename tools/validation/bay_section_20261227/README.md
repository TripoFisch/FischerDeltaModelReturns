# Salt at the inlet and temperature across the Delta

December 27, 2026 · Historical tests on the local research system

**Keep the two salt alternatives out of the model.** Temperature estimates anchored to the latest thermometer reading look more promising on the first day. Keep that method for independent testing. The data here cannot confirm what a forecaster knew in time, and the advantage over holding the last reading disappears over the full 332 hours.

## Did the missing deep salt explain the errors inland?

We replayed November 19 at 12 UTC to December 3 at 08 UTC. A first attempt to restore the tide at Martinez reduced the error there but brought in too little salt. The two new trials used that same tidal estimate as an upper layer. We estimated the difference at depth from the previous week of readings at Benicia Bridge, about 4 km away. One trial used the average difference and one used its tidal cycle. We averaged the two layers as if each contributed half the incoming volume.

| Inlet treatment | Conductivity carried inland (µS/cm) | Absolute error inland (µS/cm) | RMS error inland (µS/cm) | Port Chicago absolute error (µS/cm) |
| --- | ---: | ---: | ---: | ---: |
| Original held mean | 23,376 | 747.5 | 1,064.9 | 1,192 |
| Earlier single-depth tide | 21,245 | 884.8 | 1,306.4 | 2,283 |
| Weekly depth difference | 23,231 | 776.0 | 1,140.8 | 1,393 |
| Tidal depth difference | 22,844 | 800.5 | 1,177.8 | 1,588 |
| Last reading at each inland gauge | N/A | 792.8 | 1,062.2 | 1,845 |

The first column weights conductivity by the water entering the domain. All inland errors use the same 58 daily means from five withheld gauges. Old River, Middle River and Prisoners Point had no eligible days. The original model had smaller mean absolute errors than either layered trial at every supported station. Its own advantage over persistence depends on the metric. At Antioch the last reading won by a wide margin, 521 against 977. No matched DSM2 conductivity run was available at this issue.

The weekly correction helped on days 6–10 but worsened days 1–2 by 16%, days 3–5 by 25% and days 11–14 by 6%. The final day was partial. Measured lower-minus-upper conductivity averaged 3,972 µS/cm before issue and 2,942 after. At the bridge itself the tidal difference forecast lowered absolute error from 1,789 to 1,779, but raised RMS error from 2,089 to 2,190 over 1,328 readings. We lack the actual layer flow shares and a verified match between the Martinez sensor depth and the upper layer.

Both runs used identical water, issue state, settings, and past inputs in all 553 channels. Independent integration of each change in boundary load agreed with the solver counters within five conductivity-volume units. The absolute unaccounted fraction in both analysis and free branches was under 0.13 parts per million. Closing that balance does not validate the imposed load.

## Water temperature and suspended sediment

The two bridge sensors provide a complete pair every 15 minutes for seven days before issue and 332 hours after. We compared the two-depth mean with the last reading and with the preceding 25-hour mean. The sediment setting uses this bridge directly. The temperature boundary uses a separate Martinez thermometer.

| First issue, 332 hours | Hold 25 hours, MAE | Last reading, MAE | Add cycles to the mean, MAE |
| --- | ---: | ---: | ---: |
| Bridge suspended sediment (mg/L) | 12.09 | 12.11 | 12.22 |
| Bridge water temperature (°C) | 1.274 | 0.868 | 1.277 |
| Six configured temperature inputs (°C) | 1.148 | 0.816 | 1.145 |

The average suspended sediment concentration rose from a starting estimate of 23.3 to an observed 35.2 mg/L. The lower sensor had more than twice the mean absolute error of the upper sensor. The M2, K1 and M4 oscillations captured some larger swings but missed the rise. At the bridge and the six inflows, a 24-hour solar and M2 tide estimate left most of a cooling event unexplained. The six inflows had 5,653 measured targets. We gave each site equal weight. The largest error in the original mean was at the Mokelumne input, 1.59 °C. These results test physical inputs. They say nothing directly about fish location.

## Can we avoid starting too warm?

We fitted seven days of observations to a daily cycle and the main lunar tide, allowing a trend in the fit. We added only the predicted change in those cycles to the latest reading, without extending the trend. The thermometer can then start below yesterday’s average when water cools quickly.

| Hours after each 12 UTC issue | Site and issue pairs | Hold mean, MAE (°C) | Last reading, MAE (°C) | Start at last reading and add cycle changes, MAE (°C) |
| --- | ---: | ---: | ---: | ---: |
| 24 | 73 | 0.270 | 0.219 | 0.177 |
| 48 | 67 | 0.347 | 0.294 | 0.254 |
| 72 | 62 | 0.422 | 0.365 | 0.331 |
| 120 | 52 | 0.557 | 0.463 | 0.460 |
| 332 | 6 | 1.148 | 0.816 | 0.923 |

Each row covers all hours from the issue to that lead. The longer rows have fewer starts. The first day included 5,093 readings across 13 starts and six sites. Five potential pairs lacked support. Freeport was 2% worse than holding. The other five improved. First-day RMS error fell from 0.338 °C for the held mean and 0.305 for the last measurement to 0.244.

At **three other issue times**, 223 eligible pairs averaged 0.186 °C error against 0.238 for the last reading. All six sites improved across those clocks. At 06 UTC alone, errors rose 14% at Rough and Ready Island, 6% at Freeport and under 1% at Lisbon.

At **six additional interior stations** across all four clocks, 300 pairs averaged 0.133 °C against 0.147 for holding and 0.183 for the old mean. Holding won at Beldon Landing overall by 3%, and at Rio Vista by 36% on 12 UTC starts. At Mallard Island the new approach reduced error 25% across the four clocks. These local estimates use measurements at each thermometer. They do not test a routed temperature forecast.

We counted each eligible site and issue once and scored only raw measurements. Windows overlap. All results come from one November weather event. Seven of 13 daily starts appear to have complete weather targets when judged only by valid time. **Zero** have all four weather fields demonstrably available by issue time, even for the first 24 hours. A database that replaces older forecast issues cannot establish that the weather service missed a forecast. We did not use later weather in the estimates. Replicate in other seasons with preserved issue records before considering any change.

## Reproduction

Use Sturgeon 2.1.2 at the revision in the plans, with the earlier local watershed repairs. From this directory run `python -B verify.py` with the project Python packages and NumPy on the path. This recomputes the inlet comparisons, bridge and six-site checks, rolling temperature errors, clock tests and receipt counts. It checks a known cycle, constant water temperature and refusal of a future reading. Use `ledger.py`, `habitat.py`, `thermal_phase.py` and `starts.py` to inspect the results. JSON files retain the per-site, depth and lead errors, missing support, hashes and balances. The earlier [incoming salt study](../bay_flood_20261227/README.md) supplies the reference and the paired conductivity readings.

For full replays in a new isolated working directory use the [November storm environment](../bay_marsh_20261227/README.md). Run `section.py PACKAGE section-mean` and `section.py PACKAGE section-tide` against the read-only historical nov19-frozen directory. Run `sources.py`, `stamps.py` and `interior.py` with `PACKAGE/gauges.sqlite` as their argument to re-extract inputs. Keep the original receipts and hash new outputs separately. Two single-threaded replays took 331 seconds together and peaked at 2,524,278,784 bytes. All 53 input files matched manifest `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d` before and after. The native module digest was `1570ea445cdcbcd2622dd22c73c901a0005afd3e8142ceff73384baed0629d29`. No issued predictions, forward tests, live systems or public pages changed.
