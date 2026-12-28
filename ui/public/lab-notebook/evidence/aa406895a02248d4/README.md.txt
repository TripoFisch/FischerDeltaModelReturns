# Water entering the sloughs and the tidal marsh

Local development on December 27, 2026. Each dated plan predates the test it describes. These are retrospective diagnostics of existing archives. They leave the operational model, issued forecasts, protected future trials and released benchmark data unchanged. We have no verified archive of the hourly forecast inputs for the ten recent Gridley starts.

## Is the low Feather River flow credible?

At Gridley the river appeared to drop by nearly 29 m³/s in one hour. There were 1,481 exact pairs of stage and discharge and 767 also had an hourly Thermalito release three hours earlier. The release minus measured flow had an RMS difference of 10.46 m³/s. It fell to 1.79 in the 680 hours without an extreme deficit. The other 87 hours occurred in three continuous records between November 12 at 21 UTC and November 16 at 17 UTC, with missing hours between them. Gridley varied from 5.52 to 5.64 m³/s and the release from 35.99 to 36.59. The stage was nearly flat, ranging over just 3 mm. Stage and discharge correlated at 0.999 and could depend on the same instrument. All readings remain in the record.

Compare separate 48-hour medians using only on-the-hour observations. All numbers below are m³/s. Each has 47 or 48 readings. The three columns cover November 10–11, 13–14 and 18–19 UTC respectively.

| Gauge | Before | During | After |
|---|---:|---:|---:|
| Thermalito | 36.19 | 36.22 | 35.83 |
| Gridley | 34.40 | 5.52 | 35.20 |
| Yuba at Marysville | 15.77 | 17.75 | 24.08 |
| Bear near Wheatland | 12.57 | 12.80 | 13.25 |
| Feather at Boyd’s Landing | 46.16 | 48.99 | 63.83 |
| Boyd’s Landing 12 hours later | 46.16 | 49.50 | 66.35 |
| Boyd’s Landing 24 hours later | 45.82 | 49.50 | 70.55 |

The upstream release stayed steady, and the next Feather station rose slightly. Changes in Yuba inflow are small between the first two blocks. Tributary numbers here are context only. The comparison does not add every river to the Boyd’s Landing reach. A local diversion, use of a different flow path or an instrument problem could all matter. The nearby independent federal station and two other possible downstream feeds have no matching series in this archive.

A follow-up tried to flag a persistent drop using only earlier information. The six-hour check found 18 hours in November and none in April. An outage broke the sequence, so it missed most of the low interval. Replacing flagged values with routed releases made forecasts worse against this gauge at every tested lead. At three hours the November error rose from 1.79 to 4.95 m³/s across 751 matches. Reject substitution. A record that looks questionable cannot be removed just because it disagrees with a prediction.

## Where is the First Mallard salt going?

Use the two historical water archives for December 5–14 and 20–25 UTC. At junction 398, add flows leaving channels 488 and 489, subtract flow entering 490 and add the signed local drain and diversion. Residual RMS was below 0.000001 m³/s in both runs. Across channel 489, changes in stored volume agree with integrated endpoint flows. With linear interpolation between successive archived samples the residual was 0.061 and 0.074 m³/s. Reversing the flows would raise that to 5.13 and 6.02. Channel 488 and 490 results support the same internal orientation.

The mapped discharge gauge varies in the opposite direction. The stored sign correlated at −0.79 and −0.55, with errors of 12.88 and 17.21 m³/s. Negating for comparison only lowered those to 4.95 and 10.04. Gauge direction, placement and representativeness need to be established independently before choosing an observation convention. A solver reversal would break storage continuity.

For each quarter hour, estimate a fully mixed inlet from positive incoming flows weighted by channel-mean conductivity. Apply half weights at the ends of the run. This estimates the relative supply to channel 489 from 398, without resolving the actual concentrations at the faces. In the earlier run, about 54% came from 488, 46% from 490 and under 1% from local drainage. In the later run the shares were about 62%, 38% and under 1%. Estimated inlet conductivity was 5,559 and 5,388 µS/cm. For that direction the flow-weighted means in 489 were 5,435 and 4,982. In the opposite direction they were 5,286 and 4,608. Small changes in mixing at this junction alone cannot supply the full observed difference. The archived free-run concentrations averaged 4,467 and 6,013 µS/cm too low on matched times. These are older uninitialized channel means. They must not be compared as though they were the current restarted point forecasts.

## Sutter, Steamboat and the main channel

The December paired archive contains 576 and 1,056 water levels at Freeport and zero paired Freeport discharges. Water level by itself cannot identify upstream flow in a tidal reach. The first raw flow extract also differs from the archived station control by up to 5.57 m³/s using the mean of both endpoints. The second has 2,017 water records and 1,638 timestamps. Exclude it instead of assuming the alignment. These checks prevent attribution at either travel time.

The published station comparisons remain usable. Filtering the summed flow errors over complete 25-hour spans left 312 and 258 overlapping windows. Sturgeon averaged 33.93 and 41.29 m³/s low, DSM2 averaged 33.91 and 41.27 low. The corresponding RMS errors were 35.57 and 47.20 for Sturgeon and 35.55 and 47.19 for DSM2. These matched replays have no common issue-time hold. Neither the similar bias nor the smaller filtered sample justifies adding a new source to the network.

## Reproduction and limits

From the model repository with NumPy installed, run the following to verify the five diagnostics on the saved inputs and the previous study’s historical release and paired trial archives.

```sh
D=tools/validation/bay_marsh_20261227
python -B "$D/verify.py"
```

The two NPZ files contain only the study subsets. To repeat the extraction, run `extract.py ARCHIVE_PARENT` in a separate copy of the study with the original amber24, amber25 and amber31 archives. Their hashes are in `extract.json`. Use `stage_source.py NOVEMBER_SQLITE stage.csv` and `lower_source.py NOVEMBER_SQLITE lower.csv` with fresh output names and the read-only November 19 research snapshot. Both verify its SHA-256 against `bay_clock_20261227/history-source.json` before and after extraction. The scripts that produce each result print JSON to standard output. Times are UTC seconds. Flow is in m³/s, level in m and conductivity in µS/cm. Numeric agreement allows roundoff. Repacking an input requires refreshing its byte hash independently.

The two extractions each took at most one reported second inside isolated services with memory peaks of 8,921,088 and 9,420,800 bytes. The five desktop computations were independently repeated with the same evidence on Linux in one reported second with a peak of 83,193,856 bytes. Verify script SHA-256 `0c9a35c447069c80c3724caeb1f126f611d82a345643fce5e1ffec931de3e661`. The dedicated research machine used one numerical thread per process, bounded memory without swap and local inputs only. None of these tests modified the source archives.

## Replaying the November storm

The historical trial started November 19 at 12 UTC. It ended December 3 at 08 UTC after 332 hours. The last day has 20 hours. Use the existing 21-day own-water driver with its frozen region, tide file, input references and measurements. All 53 local snapshot files matched the materialization manifest before and after the run. The current code reproduced the seven hashed groups of water outputs and the entire free-running conductivity prediction exactly across 553 channels. The input files are packaged differently, one region file hash differs, and the two observation matrices differ.

The published study used 34 analysis gauges and had 111 withheld station-days. This earlier research snapshot used only eight analysis gauges and retained 58 withheld station-days across five of the eight planned gauges. The initialized prediction changed. Do not compare the two sets of station scores as if they covered the same observations. In this copy, initialization lowered daily mean absolute error at four of five reporting stations. At Port Chicago it raised it from 1,144 to 1,192 µS/cm over seven days. None of the four reporting sites improved in the final 20 hours. The absolute residual of the conductivity-volume balance divided by final content was below 0.00000012 for both branches, including the analysis change. This is a reproducibility test on an earlier event with revised measurements. It cannot validate a new operational setting or establish current forecast skill.

To reproduce, set SNAP to the verified materialized snapshot, keep it read-only, and run from the repository with the matching native extension. The two local path strings in the attached November output have been shortened. The comparison reads the shortened copy and the historical reference.

```sh
python -B tools/validation/assimilation/forecast_origin.py "$SNAP/region" "$SNAP/20261119T1200Z-asof" "$SNAP/gauges.sqlite" replay.json --hydraulics own --solver-days 21 --dsstool "$SNAP/runtime/dsstool"
python -B "$D/storm.py" "$D/november.json"
```

The single numerical process took 306 seconds with 2,761,310,208 bytes peak memory. The input package manifest has SHA-256 `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d`. The native module has SHA-256 `1570ea445cdcbcd2622dd22c73c901a0005afd3e8142ceff73384baed0629d29`. The driver has SHA-256 `e631cb5d35d28eea3bec73d253975c876cd83a28bdc916235cd43d725ece711a`. Before shortening paths the result had SHA-256 `445f0961faf9c09b0164caa55c341c3e40be700f0bb8f85b1f5cff9c095d1ded`. Wall times will vary.
