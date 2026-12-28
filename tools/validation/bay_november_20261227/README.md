# Tracking the November storm through the Delta

Local science notebook, December 27, 2026. Six preregistered questions use the earlier published November 19 event with the sparse observation snapshot. All times are UTC. The 332-hour evaluation starts after November 19 at noon and ends December 3 at 08. Day 14 contains 20 hours. This is a diagnostic replay with revised data. It cannot establish what a real-time operator knew or verify a new operational forecast.

## Incoming flow matters more than a constant branch correction

Channel 414 represents Freeport, 379 Sutter Slough, 383 Steamboat Slough and 421 the Sacramento above the Delta Cross Channel. Compare mean endpoint flow over the five-minute step ending at the exact gauge time. Use the same operator on Sturgeon and archived DSM2 HYDRO water. The transport state uses 60 percent of the current Sturgeon endpoint and 40 percent of the previous endpoint. These values differ from an instantaneous velocity or a single surveyed section. All errors below are RMS in m³/s. Hold means keeping each station’s observation at issue.

| Gauge | Pairs | Sturgeon | DSM2 | Hold |
|---|---:|---:|---:|---:|
| Freeport CDEC | 1,229 | 223.32 | 223.32 | 157.48 |
| Freeport USGS | 1,328 | 218.46 | 218.46 | 152.91 |
| Sutter | 1,323 | 52.25 | 52.24 | 21.54 |
| Steamboat | 1,327 | 53.97 | 53.99 | 94.62 |
| Sacramento | 1,251 | 128.86 | 128.82 | 142.22 |
| Three downstream channels summed | 1,246 | 219.24 | 219.23 | 248.09 |

On 1,208 simultaneous observations the mean error was +144.3 at Freeport and +127.4 downstream. The RMS difference between those two errors was 48.9. At a three-hour upstream offset it was 97.5 on 1,184 matches. The local mean residual is negative even though total flow is high. An added constant supply could worsen this event.

Use half of each boundary channel’s volume and all of channels 415–420 for the storage balance between the four midpoints. Sum external inputs at nodes 335–341. Sturgeon’s net measured increase in stored model water was 1,965,712 m³ compared with 1,965,839 m³ integrated from boundary and lateral flows. The unclosed rate was 0.0069 m³/s RMS, with one peak of 0.43. DSM2’s RMS was 0.0012. This local diagnostic cannot verify a whole-Delta water budget.

## Why complete windows can give the wrong impression

Over strictly complete 25-hour windows supported by CDEC Freeport and all three branches the summed bias was −22.69 m³/s, opposite to the full-period result. Only 185 overlapping centers survived, all between hours 57.75 and 103.75. CDEC and USGS were exactly equal on all 1,229 common observations. With USGS and the same completeness rule, 921 centers between hours 32.5 and 317 survived and the bias was +121.05. Requiring at least 90 percent of the time weights gave +120.13 for CDEC and +119.74 for USGS. Missing samples were given zero weight, with no replacements. The raw weighted bias agrees with the filtered bias on the same support. The choice of times accounts for the reversal.

## First Mallard

At all 1,328 available quarter hours Sturgeon and DSM2 both disagreed with the reported discharge sign 1,151 times. Sturgeon’s mean of the two ends correlated at −0.58 with the gauge. RMS error was 17.38 m³/s against 17.37 for DSM2 and 11.22 for holding the last reading. Negating the two model series only for diagnosis lowered both to 9.47 and left 177 sign disagreements. The model’s junction 398 balances to 0.00000031 m³/s RMS or better. Channel 488 supplied 55.8 percent of the water drawn from this junction by 489 under a fully mixed junction assumption. The finding repeats the later archive’s pattern. There is no independent station-direction evidence here, so do not reverse the solver or score the alternative sign as a win.

## Salt against holding the last reading

The observed matrix hash, daily means and sample counts reproduced on all 166 previously scored station-days. The five reporting withheld gauges supplied 58, the other 108 were among sites available to initialize the solver. Bacon Island, Middle River and Prisoners Point had no eligible days on this verification clock. Use all valid paired samples at quarter hours, at least 48 per day, with the original rule also in the last partial bin. All eight withheld gauges have a measurement at issue. Receipt times are unknown. Initializing once reduced mean absolute error over the 58 pairs from 800.9 to 747.5 µS/cm. Holding the observed conductivity gave 792.8. The initialized run beat the hold at Port Chicago, Emmaton and Jersey Point. It lost at Antioch and Collinsville. The last 92 hours had a mean absolute error of 1,420.5 against 864.0 for the hold. No external DSM2 conductivity forecast was available on these times. Water comparisons are separate.

## Testing the Sacramento input directly

One controlled run held the Sacramento boundary at node 330 to the last full tidal mean from 100 consecutive USGS readings through issue, 363.37 m³/s. This changes only the future of one inflow. It removes about 181 million m³ relative to the supplied hydrograph during this event. All 2,065 sampled records through issue were identical for the stored channels, volumes and lateral inputs. The local storage residual remained small at 0.00725 m³/s RMS. This trial has different forcing from DSM2 and cannot establish a competitive forecast win.

| Lead days | Summed flow RMS with original inflow | RMS with fixed mean |
|---|---:|---:|
| 1–2 | 84.90 | 188.12 |
| 3–5 | 95.31 | 189.13 |
| 6–10 | 232.42 | 100.06 |
| 11–14 | 295.27 | 81.83 |
| All available | 219.24 | 132.97 |

Sutter improved from 52.25 to 41.80 m³/s overall but produced 80 false negative flows versus 29 sign disagreements of either kind in the control. Holding the Sutter observation itself did much better on this event. Steamboat improved from 53.97 to 36.41 and the main stem from 128.86 to 81.01. First Mallard changed by only 0.02. The wrong storm magnitude matters most late. The fixed mean would give away much of the short-range signal and is rejected as a general replacement.

## Letting hourly gauges contribute

The original initializer computes its expected number of readings using the union of all station timestamps. An hourly record can be disqualified because of a different instrument’s frequency. In a local trial compute separate model and observed means within each occupied hour at identical times. Give each such hour equal weight. Require at least half of the 25 hourly bins and keep the existing innovation and placement limits. Observations after the cutoff never enter the analysis. Synthetic tests include clusters, shifted clocks, missing sites and changes at another gauge.

| Lead days | Station-days | Free | Original initialization | Hourly trial | Hold |
|---|---:|---:|---:|---:|---:|
| 1–2 | 10 | 640.0 | 595.2 | 600.7 | 1,104.7 |
| 3–5 | 15 | 539.8 | 410.0 | 355.9 | 580.8 |
| 6–10 | 18 | 661.2 | 552.6 | 514.0 | 737.0 |
| 11–14 | 15 | 1,336.9 | 1,420.5 | 1,451.9 | 864.0 |
| All | 58 | 800.9 | 747.5 | 730.6 | 792.8 |

Entries are daily mean absolute errors in µS/cm. Each station-day receives equal weight. The trial used 17 gauges instead of eight. Four of five reporting withheld sites improved against the original initialization. Collinsville worsened from 1,142.7 to 1,155.4. The hourly trial also worsened days 1–2 and 11–14. No aggregate lead band or site worsened by five percent. The final partial day alone worsened from 1,496.7 to 1,523.6. The conductivity-volume residual relative to final content stayed below 0.000000024, with analysis changes accounted separately. The trial passes the local screening checks but requires separate events. Keep it in research only.

## Reproduction

In the repository’s Python environment with NumPy and the matching native extension, run `python -B tools/validation/bay_november_20261227/verify.py`. This checks the saved extracts, identical pre-issue samples, common dates, storage calculations, synthetic coverage tests and six score summaries. See `bay_marsh_20261227/november.json` for the original sparse control and `bay_clock_20261227/history.csv` for the flow observations.

Full numerical reproduction requires the same verified November 19 materialization from the previous audit. From an empty scratch directory, run `capture.py SNAP`, `gauges.py SNAP`, `hourly.py SNAP` and `hold_trial.py SNAP` by absolute script path with SNAP set to the read-only snapshot. The scripts import the original forecast-origin driver. The two hydraulic jobs stop before the expensive conductivity warmup. Use the paired water and gauge files to run `hydro.py`, `mallard.py`, `coverage.py`, `forcing.py`, `skill.py` and `skill.py --hourly`. Each prints its score JSON. Keep raw receipts named hydro.json and forcing.json distinct from hydro-flow.json and forcing-scores.json.

The isolated Linux jobs verified all 53 frozen input files before and after execution. Native code and driver hashes are the ones in the previous November audit. The water capture took 121 s and peaked at 756,457,472 bytes. The gauge check took 3 s and 34,160,640 bytes. The changed inflow took 125 s and 734,420,992 bytes. The complete hourly salt run took 322 s and 1,260,802,048 bytes. One numerical thread per job, no swap. All solver alternatives are confined to these experiments.

Verification passed on the desktop and the guest. The guest check finished in under a reported second with 41,902,080 bytes peak memory. Verification script SHA-256 `d464518e1d66ac00b0df3ecdf02c414318fc1b6399ed99b8bfd73c47b13bf110`.
