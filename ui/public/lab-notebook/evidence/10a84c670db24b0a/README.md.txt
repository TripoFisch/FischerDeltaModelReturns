# Can we carry the tide inland from Martinez?

Seven studies registered December 27, 2026. All are local. An accurate input is valuable only if the solver carries the right amount of salt into the Delta. These tests separate the concentration at the sea end, the concentration of the water actually entering on flood tides, and the error against instruments farther inland.

## The gauge at Martinez

Forecast from midnight UTC each day. Use only measurements available by timestamp through that instant, then compare with all subsequent reported hours to day 14. The August 4 to December 2 historical archive has 99 qualifying starts with 33,238 pairs, but only 2,686 distinct target hours. These overlapping windows share tides. The measurements were retrieved later. Their individual revision times are unknown.

| Lead | Last reading | Last 25-hour mean | Repeat lunar day | Two harmonics |
|---|---:|---:|---:|---:|
| 1–3 days | 6250 | 4370 | 2864 | 3171 |
| 4–7 days | 6479 | 4509 | 4485 | 3476 |
| 8–14 days | 6453 | 4571 | 5354 | 3006 |
| All hours | 6418 | 4511 | 4673 | 3182 |

Values are root mean square errors in µS/cm. Repeating the last 24 hours 50 minutes was best early and worse than using a constant mean after a week. It lost to the mean at 58 starts over the full horizon. The seven-day fit to M2 and K1 had zero such losses. Its full-horizon errors in the earlier and later halves were 3,280 and 3,079. A fit to the past gives a linear trend its own term so it does not get counted as a tide. Only tidal terms are carried forward around the last 25-hour mean. The earlier study’s provider flags are blank spaces. Trim whitespace and keep only the hard-range checks. All 2,881 archived rows had a space in the flag field. A blank flag is no guarantee of quality.

## Five western stations

This separate test asks how a station-only predictor compares with both hydraulic models on previously scored December replays. It uses Sturgeon and DSM2 values interpolated to the measurement second under the previous clock audit. Assemble unique earlier readings from the same historical archive. Require the latest reading to be at least one hour before issue, seven days of history with 90% hourly coverage and no interval over six hours. Cutoffs were 75 minutes before issue except at Emmaton, where they were 60 minutes. No future measurement can enter that history.

| Site | Pairs | Different measured times | Sturgeon | DSM2 | Last | Mean | Repeat | Two harmonics |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Mallard Island | 1412 | 207 | 2123 | 2085 | 4363 | 3298 | 2422 | 2367 |
| Port Chicago | 1412 | 207 | 4008 | 4006 | 7160 | 5084 | 4375 | 3917 |
| Martinez | 1299 | 187 | 4150 | 4167 | 6312 | 4316 | 2762 | 2637 |
| Collinsville | 1517 | 212 | 1725 | 1712 | 4039 | 3224 | 2198 | 2452 |
| Emmaton | 1534 | 213 | 1311 | 1309 | 1220 | 952 | 825 | 844 |

The values are RMS errors in µS/cm across nominal hours 6 through 119. An alternative forecast at the instrument has no conservation requirement. It cannot replace transport between instruments. These reconstructed historical holds differ from the archived as-issued baseline and cannot fill its missing records on a public scorecard. The results point toward Emmaton and the sea input. Both hydraulic models still outperform both tidal predictors at Mallard Island and Collinsville.

## When the habitat boundary passes Emmaton

Use the same 80 qualifying daily profiles from the preceding habitat experiment. On the 22 false inland days, measured daily Emmaton conductivity averaged 662 µS/cm below the surface threshold of 2,640. Sturgeon put it 158 above, DSM2 154 above. Both models maintained the measured direction of the salinity gradient. Sturgeon was too salty by 1,847 at Mallard Island, 1,143 at Collinsville and 820 at Emmaton. The last bias was still 726 when each measured hour got one vote.

All 22 misses had 24 contiguous hours. Circularly shifting a complete day by up to three hours changed its average by less than 0.000001 µS/cm. The error in the crossing survives a change in timing alone. At Emmaton the within-day swing was 2.67 times the measured swing. Its best alignment was at the early edge of the three-hour search. The exact delay is unresolved. Daily offset accounts for 28% of squared error at this meter. The 22 misses split 6, 5, 5 and 6 across leads beginning at 24, 48, 72 and 96 hours.

On those 528 pairs covering just 90 distinct readings the archived last reading scored 1,131 RMS versus 1,569 for Sturgeon and 1,558 for DSM2. Even on the 58 days with the crossing in the correct reach, the last reading scored 942 versus 1,057 and 1,076. This grouping depends on the Sturgeon outcome and cannot rank predictors independently. Study mean salt transport and the excess tidal excursion together. A surface indicator alone cannot tell us where fish are.

## Separating the spring and neap signal

A separate test replaced the two-frequency fit with M2, S2, K1 and O1 and extended the history to 28 days. This gives the model enough cycles to distinguish the solar and lunar contributions. The synthetic four-frequency reconstruction recovered the prescribed variation to within 0.000001 µS/cm. With the longer history, 78 midnight starts and 26,182 pairs remained. They covered 2,182 distinct measured hours.

| Horizon | Seven-day fit | Four constituents |
|---|---:|---:|
| Days 1–3 | 3110 | 2193 |
| Days 4–7 | 3390 | 2563 |
| Days 8–14 | 2967 | 2701 |
| All | 3124 | 2560 |

The four-constituent RMS error fell in both halves of the period and did not lose a full-horizon comparison at any of the 78 starts. These windows overlap and have already informed development. This qualifies the longer fit for a future test of transport and budget, with all inputs limited to those known at the start. It has not yet been applied to the inland model in these studies.

## What the tide actually brings into the Delta

November 19, 2026 at 12 UTC through December 3 at 08 UTC. Three controlled changes to the incoming concentration at node 361 used exactly the original water, pre-issue transport and initial salt adjustment. The future measurement experiment deliberately used observations as input. It has no forecast standing. The measured series began an hour after issue and the longest interval between reports was four hours. Carry readings between reports and keep the control until the first one.

| Incoming signal | MRZ RMS error | Mean over time | Mean weighted by incoming water | Port Chicago daily MAE | All 58 station-days MAE |
|---|---:|---:|---:|---:|---:|
| Original | 4166 | 23369 | 23376 | 1192 | 747.5 |
| Repeat lunar day | 4770 | 23425 | 20565 | 1880 | 830.9 |
| Seven-day harmonic fit | 2362 | 23416 | 21916 | 1799 | 827.8 |
| Future observations, diagnostic | 0 | 23788 | 21173 | 2097 | 863.1 |

Concentrations and errors are in µS/cm. The original archive has 306 paired meter times. Holding the final pre-issue boundary input at Martinez scored 6,268 RMS. Holding the most recent measured values at the inland gauges scored 792.8 MAE. No matched DSM2 trajectory is present for this specific event. The final day had just 20 hours. Of the eight withheld stations, five contributed daily pairs. Both forecast alternatives helped days 6–10 but hurt earlier and later leads. Port Chicago got worse by 58% with the repeat and 51% with the harmonic fit. Reject both as direct replacements.

Even feeding the measured concentration made the inland score worse. The signal has a slightly higher mean yet contains less salt during the flood. The model admitted 5.624 billion m³ and exported 5.960 billion m³. The reduction in incoming conductivity times volume was 15.81, 8.21 and 12.39 trillion µS/cm·m³ for the repeat, harmonic fit and measured input respectively. Independent integration agreed with the solver’s counter changes to within five of those units. The largest absolute unaccounted fraction was below 0.14 parts per million. Conductivity times volume is a transport proxy. It cannot be read as kilograms of salt. Check the timing of flood exchange against the meter and the concentration at depth before changing the boundary rule.

## Reproduction and limitations

From this folder, put the model’s `python` directory and its scientific dependencies on the import path. Run `python -B verify.py`. This recomputes all five summaries and checks numerical agreement, hashes, case support, pre-origin identity, water, and initialization. Files `hours.py`, `spring.py`, `west.py`, `causes.py` and `carry.py` each print their own summary. The first two read only the quality-decision member of the previously published Martinez archive, after verifying both archive and member hashes. Series use exact UTC timestamps and conductivity in µS/cm. Internal gaps in the measured history are interpolated before issue. The final observation must exist. Measurements used as targets are never filled.

To repeat the expensive stage, use the same offline guest build as the Port Chicago study and an empty research directory. Invoke `sea.py PATH_TO_NOV19_FROZEN MODE` separately with `repeat`, `harmonic` and `observed`. Preserve the other studies’ inputs in their existing relative paths. Each run compares original driver inputs with the archived control before changing the incoming concentration. The new values, old values, five-minute timestamps and independent flood and ebb exchange estimates are retained in NPZ files. Each replay JSON identifies the actual replacement trace. Regenerating an archive can change its byte digest.

The three single-thread jobs ran concurrently for 353 seconds with a combined peak of 3,787,001,856 bytes. Native module SHA-256 `1570ea445cdcbcd2622dd22c73c901a0005afd3e8142ceff73384baed0629d29`. All 53 snapshot files matched manifest `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d` before and after the trials. These are replays using archived inputs, including revised historical records. No protected data, public model, published score or live issue was changed.
