# Can pressure improve an issued tide level?

A four-week fit looked promising on the known November 19 case. It reduced six-gauge stage RMS from 1.041 to 0.842 feet and Sugar Cut flow RMS from 201.43 to 179.14 cfs. On sixteen earlier Martinez starts its tide-level error **rose** from 9.17 to 9.54 cm. All three proposed replacements failed the full screen. Keep the seven-day control.

## Comparing the earlier starts

These are the means of individual 14-day RMS errors, in centimetres. Each entry compares exactly the same measurements and dates within its row. The first 16 tests start at 12 UTC on January 1, 2026 and recur every 14 days through the interval ending August 13. Companion gauges use each site's own astronomical tides. They test transfer of the method. They do not show an operational forecast for those sites.

| Gauge | Starts | Seven-day fit | Four-week fit | Relaxed background | Last observed level |
|---|---:|---:|---:|---:|---:|
| Martinez | 16 | 9.17 | 9.54 | 9.31 | 66.46 |
| Port Chicago | 14 | 9.01 | 9.50 | 9.20 | 64.21 |
| Richmond | 16 | 7.51 | 7.64 | 7.29 | 71.47 |
| San Francisco | 16 | 6.80 | 7.11 | 6.90 | 71.93 |

The pressure arm needs a valid instrument history. Its early Martinez comparison excludes the first date, which had incomplete December pressure. Port Chicago has two unsupported lookbacks. The original fixed support gate applies to every arm.

| Gauge | Starts | Day 1 control → pressure | Full control → pressure | Full starts improved |
|---|---:|---:|---:|---:|
| Martinez | 15 | 7.54 → 7.30 | 8.80 → 8.82 | 9 |
| Port Chicago | 14 | 8.42 → 8.24 | 9.01 → 9.28 | 9 |
| Richmond | 16 | 4.74 → 4.09 | 7.51 → 7.31 | 11 |
| San Francisco | 16 | 4.00 → 3.89 | 6.80 → 6.72 | 11 |

## Mechanisms and clocks

The [CO-OPS source](https://api.tidesandcurrents.noaa.gov/api/prod/) provides astronomical predictions on MLLW every 15 minutes, pressure in hPa and measured levels every six minutes. The [NOAA description](https://tidesandcurrents.noaa.gov/glossary.html) explains how air pressure affects the equilibrium level. Anomalies in weather, freshwater inflow and storage can survive a short tide fit.

* The control reproduces the runner's seven-day fitted shift, scale and offset, then blends the current discrepancy away over one day. The four-week arm repeats the same procedure on 28 days.
* The relaxed-background arm retains the seven-day shape. The recent mean of the last 100 quarter-hour residuals returns exponentially to the 28-day mean with a 48-hour time constant. The same one-day blend reconciles the initial level.
* In the pressure arm, the inverse-barometer level in metres is −100 times the observed pressure anomaly in hPa divided by 1025 kg/m³ and 9.80665 m/s². The pressure reference is the preceding 28-day mean. Subtract the last seven days' mean response and carry the current anomaly forward with a 48-hour decay. Ramp the correction in during the first day. This does not predict future storms.

The original event-level MRZ series on NAVD88 comes from the historical gauge archive. Its overlap with the freshly retrieved astronomical prediction at Martinez-Amorco Pier 9415102 matched at all 4,704 common times. MRZ has 986 occupied quarter hours on November 19's challenge, representing every hour. This is a sparser check than the later 1,325 CDEC observations in the [barrier study](../delta_barrier_clock_20261231/README.md). The control reproduces the stored tide to within 0.000001 ft. All later observations were removed from both input arrays and every forecast was reproduced exactly before scoring. Reissued astronomy, later receipts and revised instrument values still prevent a prospective claim.

At the companion gauges the observations must be verified and free of flags. The six-minute readings interpolate to prior quarter hours only across valid neighbors. Scores use actual coincident timestamps at 30-minute spacing. Each lookback and score requires at least 80% of distinct hours. Twelve-hour repeats and duplicate timestamps are withheld. Short comparisons omit harmonic phase. Stage phase errors use the prior study's M2, S2, K1 and O1 fit, with early peaks negative. Level errors in [the full rows](paired.csv) are in metres.

A vertical reference is arbitrary. The extension helper defaults to a zero floor. The original Martinez control preserves that behavior and none of its 29,552 predicted levels hit the floor. The companion comparisons use signed MLLW elevations throughout. Clipping that control at zero would raise San Francisco's first-day RMS by 21.6% and Richmond's by 13.6%. A [synthetic check](datum.json) reproduces the problem with a reference shift of two metres. This is a portability issue. No current Martinez error was traced to clipping.

## One known downstream challenge

Only the November 19 run has the forecast tide recipe. It ends after 332 h. Each arm replaces only its 15-minute Martinez trace after issue with five-minute linear interpolation and otherwise repeats the pinned hydraulics. Every original water state through issue is identical. Relative channel continuity errors stayed below 0.000001. All non-tidal boundary conditions are shared with the original archive. This is a sensitivity study and cannot establish a head-to-head win against DSM2.

| Incoming tide | Mean southern stage RMS, ft | Sugar Cut flow RMS, cfs | Local stage M2 lead, minutes |
|---|---:|---:|---:|
| Original | 1.041 | 201.43 | 67.2 |
| Four weeks | 0.842 | 179.14 | 49.1 |
| Relaxed background | 0.901 | 194.79 | 63.5 |
| Pressure | 0.998 | 199.52 | 66.5 |

The four-week arm reduces both rising and falling water errors on that case. It failed on all four gauges in the earlier comparison. None of the alternatives merits a public change. The pressure result warrants a separate test with archived pressure forecasts.

## Reproduction

Use the same pinned software and private paths as the barrier experiment. Keep all original receipts read-only. Use isolated processes for hydraulic studies. No full forcing archive is published here.

1. Verify the 118 [marine receipts](noaa.json) and stored gauge SQLite digest. `python marine.py WORK/noaa` is for new acquisition only. Revised data require a separate experiment.
2. `python forward.py STORE WORK/noaa BARRIER WORK/sealed` reproduces the [sealed predictions](predictions.json). Compare source hashes before scoring. Original file timestamps are preserved only in the original receipts.
3. `python skill.py STORE WORK/noaa WORK/sealed WORK/results` generates [all scores](paired.csv) and the [screen and coverage](outcome.json). `python datum.py WORK/results/datum.json` checks reference invariance.
4. Run `python through.py ARM STORE INPUTS SUGAR PHASE BARRIER WORK` once for each of `long`, `relax`, `pressure` and finally `downstream`. Check [hydraulic results and digests](downstream.json). The original in-process wrapper labels its intervention “tide”. The surrounding receipt identifies the forecast method and excludes later measured tides from the replacement function.
