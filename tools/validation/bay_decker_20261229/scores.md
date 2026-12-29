# Emmaton and regional conductivity scores

These replays start at 08 UTC on the indicated day in 2026 except November 19, which starts at 12 UTC. The first five windows last 336 hours. November 19 has 332. Historical forcing may include later reconstructions. These scores do not establish operational forecast skill.

The target is specific conductance in µS/cm. Root mean square error (RMSE) gives more weight to large misses. Mean absolute error (MAE) measures their typical size. Positive bias means the model is too salty. The guarded control excludes eight evaluation gauges, including Emmaton, from the initial correction.

## At the Emmaton instrument

| Start | Readings | Control RMSE | MAE | Bias | Hold RMSE | Pier RMSE | QUAL endpoint RMSE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 Aug | 1344 | 339.25 | 233.18 | 221.07 | 34.57 | 339.04 | N/A |
| 3 Sep | 1344 | 716.59 | 566.90 | 557.18 | 158.98 | 716.22 | N/A |
| 3 Oct | 1344 | 1086.17 | 856.93 | 824.00 | 636.81 | 1085.52 | 1194.38 |
| 18 Oct | 1343 | 1004.99 | 780.89 | 506.42 | 1489.07 | 1004.44 | 1097.22 |
| 2 Nov | 1344 | 1199.81 | 950.64 | 707.43 | 1870.26 | 1199.20 | 1299.31 |
| 19 Nov | 1189 | 821.56 | 614.57 | -70.99 | 688.08 | 821.33 | N/A |

The archived DSM2 QUAL output at Emmaton is at a junction. The Sturgeon extraction is in the side branch. The QUAL column is context only. A comparison at matching times still samples different water. The registered pier moves 1.584 modeled metres relative to the guarded control. The [clock test](clock.md) uses a separate intersection of timestamps and has slightly different scores.

## What is covered?

A station and start need 24 observations in a window for eligibility. Holding the last reading also requires an eligible measurement within six hours before issue. The right two columns cover only the eight gauges excluded at initialization. Repeated sites and overlapping windows are correlated.

| Window | Supported station runs | Control beats hold | Supported excluded runs | Control beats hold there |
| --- | ---: | ---: | ---: | ---: |
| Whole | 233/258 | 96/231 | 48/48 | 23/48 |
| Days 1–2 | 229/258 | 65/229 | 47/48 | 20/47 |
| Days 3–5 | 230/258 | 88/230 | 48/48 | 20/48 |
| Days 6–10 | 233/258 | 105/231 | 48/48 | 26/48 |
| Days 11–14 | 233/258 | 105/231 | 48/48 | 22/48 |
| Week two | 233/258 | 104/231 | 48/48 | 23/48 |
| Day 14 | 220/258 | 113/218 | 44/48 | 22/44 |

Beldon Landing lacked full support on every start. OH4 lacked it on both October starts. The final November archive lacked it at 18 of 43 sites. Two eligible full station runs lacked hold values, Grant Line Canal East on October 3 and OH4 on November 2. The [scores by station](pier-scores.json) show counts even for ineligible intervals. No missing value was replaced by zero.

## Where does the control beat DSM2 QUAL?

Only the October 3, October 18 and November 2 archives have matched predictions. The seven nominal common sites omit Emmaton. The five-site sensitivity also omits Port Chicago and Prisoners Point because their extraction positions are uncertain. Each supported station and start has equal weight. Typical margins are medians within the winning and losing groups, relative to QUAL. Error columns are RMSE in µS/cm on exactly the same valid readings.

| Window | Sites | Wins | Control | QUAL | Hold | Typical win | Typical loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole | 7 | 14/21 | 853.08 | 859.41 | 1266.42 | 6.28% | 0.40% |
| Whole | 5 | 10/15 | 607.94 | 616.17 | 1011.56 | 8.09% | 0.40% |
| First five days | 7 | 14/21 | 851.02 | 860.91 | 1190.79 | 8.61% | 0.50% |
| First five days | 5 | 10/15 | 593.32 | 606.86 | 950.60 | 13.34% | 0.50% |
| Week two | 7 | 14/21 | 851.64 | 855.61 | 1330.83 | 2.85% | 0.30% |
| Week two | 5 | 10/15 | 626.97 | 631.68 | 1053.34 | 4.40% | 0.43% |

The studies retain the raw scores. The [matched comparisons](pier-paired.json) separately perturb readings by ±3% and drop the individual sample with largest squared-error influence. Those stresses do not establish a sensor accuracy rating. The 14-day QUAL comparison covers historical replays, not a claim about a competitor's issued forecast length.

## How each trial moved the local error

Each percentage is the median of paired RMSE changes across starts relative to the guarded single-section control. A negative percentage means a smaller error. A win is a smaller RMSE over a start. Amplitude and absolute peak errors summarize the fitted 12.4206-hour tide across all six starts. Decimals distinguish close numerical results and do not represent field precision. The two hypothetical pin bounds are sensitivity checks only.

| Trial | Whole wins | Change | Week-two wins | Change | Amplitude miss, µS/cm | Peak miss, h |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Guarded control | — | — | — | — | 391.541 | 1.61508 |
| Six streams, bend memory | 6/6 | -0.06069% | 6/6 | -0.05176% | 390.685 | 1.61295 |
| Registered pier, whole section | 6/6 | -0.05338% | 5/6 | -0.05048% | 391.232 | 1.61487 |
| Registered pier, bank mean | 6/6 | -0.20988% | 6/6 | -0.19345% | 389.347 | 1.60648 |
| Registered pier, upper bank | 6/6 | -0.07264% | 6/6 | -0.06952% | 390.200 | 1.61361 |
| Hypothetical pin, 5 m upstream | 6/6 | -0.18114% | 5/6 | -0.17132% | 390.492 | 1.61439 |
| Hypothetical pin, 5 m downstream | 0/6 | 0.07447% | 1/6 | 0.07043% | 391.972 | 1.61536 |
| Split marsh, separate inventories | 1/6 | 0.01945% | 1/6 | 0.01808% | 392.290 | 1.61600 |
| Split marsh, tidal exchange | 1/6 | 0.01534% | 1/6 | 0.01346% | 392.125 | 1.61581 |
| Transverse pressure | 6/6 | -0.05950% | 6/6 | -0.05025% | 390.706 | 1.61286 |
| Pressure with stable mixing | 6/6 | -0.03729% | 6/6 | -0.03229% | 390.895 | 1.61286 |
| Pressure without bend force | 6/6 | -0.06101% | 6/6 | -0.05161% | 390.660 | 1.61281 |
| Flow shares to 1 m | 6/6 | -0.06074% | 6/6 | -0.05172% | 390.669 | 1.61295 |
| Area and flow to 1 m | 6/6 | -0.06074% | 6/6 | -0.05172% | 390.670 | 1.61295 |
| Flow shares to 3 m | 6/6 | -0.12666% | 6/6 | -0.12080% | 389.947 | 1.61125 |
| Moving thirds to 3 m | 6/6 | -0.06944% | 6/6 | -0.06071% | 390.541 | 1.61251 |
| Fixed cuts to 3 m | 6/6 | -0.06549% | 6/6 | -0.05624% | 390.643 | 1.61286 |
| Two river sources by side | 6/6 | -0.06069% | 6/6 | -0.05178% | 390.685 | 1.61295 |
| Two river sources by density | 6/6 | -0.06068% | 6/6 | -0.05176% | 390.684 | 1.61295 |
| River sources and transverse pressure | 6/6 | -0.05951% | 6/6 | -0.05026% | 390.706 | 1.61286 |
| Axial pressure across the section | 6/6 | -0.05623% | 6/6 | -0.04757% | 390.723 | 1.61287 |
| Axial pressure in each strip | 6/6 | -0.05591% | 6/6 | -0.04725% | 390.727 | 1.61286 |
| Axial pressure and stability | 6/6 | -0.03413% | 6/6 | -0.02983% | 390.924 | 1.61261 |

## Did the improvement transfer?

These full-period results show holding comparisons, mean paired percentage changes in all eligible station errors and in those excluded from initialization, and exact win counts against raw QUAL. The two error columns at right are Sturgeon mean RMSE in µS/cm on the seven- and five-site sets. Unchanged win totals can conceal worse errors. Additional short-lead tests and adverse changes appear in the linked reports.

| Trial | Beats hold | Excluded | All change | Excluded change | Wins at 7 | Error | Wins at 5 | Error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Guarded control | 96/231 | 23/48 | — | — | 14/21 | 853.0790 | 10/15 | 607.9352 |
| Six streams, bend memory | 96/231 | 23/48 | 0.00031% | -0.00662% | 14/21 | 853.0805 | 10/15 | 607.9352 |
| Registered pier, whole section | 96/231 | 23/48 | -0.00132% | -0.00642% | 14/21 | 853.0790 | 10/15 | 607.9352 |
| Registered pier, bank mean | 96/231 | 23/48 | -0.00382% | -0.02669% | 14/21 | 853.0805 | 10/15 | 607.9352 |
| Registered pier, upper bank | 96/231 | 23/48 | -0.00006% | -0.00841% | 14/21 | 853.0805 | 10/15 | 607.9352 |
| Hypothetical pin, 5 m upstream | 96/231 | 23/48 | -0.00449% | -0.02179% | 14/21 | 853.0790 | 10/15 | 607.9352 |
| Hypothetical pin, 5 m downstream | 96/231 | 23/48 | 0.00185% | 0.00896% | 14/21 | 853.0790 | 10/15 | 607.9352 |
| Split marsh, separate inventories | 96/231 | 23/48 | -0.00224% | 0.00059% | 14/21 | 853.0855 | 10/15 | 607.9481 |
| Split marsh, tidal exchange | 96/231 | 23/48 | -0.00189% | 0.00025% | 14/21 | 853.0832 | 10/15 | 607.9440 |
| Transverse pressure | 96/231 | 23/48 | 0.00038% | -0.00642% | 14/21 | 853.0806 | 10/15 | 607.9352 |
| Pressure with stable mixing | 96/231 | 23/48 | 0.00075% | -0.00365% | 14/21 | 853.0802 | 10/15 | 607.9348 |
| Pressure without bend force | 96/231 | 23/48 | 0.00040% | -0.00661% | 14/21 | 853.0806 | 10/15 | 607.9351 |
| Flow shares to 1 m | 96/231 | 23/48 | 0.00032% | -0.00663% | 14/21 | 853.0805 | 10/15 | 607.9352 |
| Area and flow to 1 m | 96/231 | 23/48 | 0.00032% | -0.00663% | 14/21 | 853.0805 | 10/15 | 607.9352 |
| Flow shares to 3 m | 96/231 | 23/48 | 0.00028% | -0.01449% | 14/21 | 853.0817 | 10/15 | 607.9348 |
| Moving thirds to 3 m | 96/231 | 23/48 | 0.00046% | -0.00753% | 14/21 | 853.0808 | 10/15 | 607.9352 |
| Fixed cuts to 3 m | 96/231 | 23/48 | 0.00027% | -0.00719% | 14/21 | 853.0806 | 10/15 | 607.9351 |
| Two river sources by side | 96/231 | 23/48 | 0.00031% | -0.00662% | 14/21 | 853.0805 | 10/15 | 607.9352 |
| Two river sources by density | 96/231 | 23/48 | 0.00031% | -0.00662% | 14/21 | 853.0805 | 10/15 | 607.9352 |
| River sources and transverse pressure | 96/231 | 23/48 | 0.00038% | -0.00642% | 14/21 | 853.0806 | 10/15 | 607.9352 |
| Axial pressure across the section | 96/231 | 23/48 | 0.00044% | -0.00611% | 14/21 | 853.0805 | 10/15 | 607.9351 |
| Axial pressure in each strip | 96/231 | 23/48 | 0.00045% | -0.00607% | 14/21 | 853.0805 | 10/15 | 607.9351 |
| Axial pressure and stability | 96/231 | 23/48 | 0.00088% | -0.00332% | 14/21 | 853.0801 | 10/15 | 607.9345 |

## Do the two layers reproduce the reports?

Each paired day must have the correct sign and between half and twice the observed difference. Mean and daily range each require four of six such days, at both day boundaries. The last column is the median absolute modeled range contrast as a percentage of the observed contrast, without the sign requirement, for daylight midnight. All six dates are in September and October.

| Mechanism | Mean 07 UTC | Range 07 | Mean 08 UTC | Range 08 | Size at 07 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Six streams, bend memory | 0/6 | 0/6 | 0/6 | 0/6 | 1.699% |
| Registry point, two layers | 0/6 | 0/6 | 0/6 | 0/6 | 1.689% |
| Transverse pressure | 0/6 | 0/6 | 0/6 | 0/6 | 1.595% |
| Pressure with stable mixing | 0/6 | 0/6 | 0/6 | 0/6 | 0.321% |
| Pressure without bend force | 0/6 | 0/6 | 0/6 | 0/6 | 1.561% |
| Flow shares to 1 m | 0/6 | 0/6 | 0/6 | 0/6 | 1.721% |
| Area and flow to 1 m | 0/6 | 0/6 | 0/6 | 0/6 | 1.705% |
| Flow shares to 3 m | 0/6 | 0/6 | 0/6 | 0/6 | 1.694% |
| Moving thirds to 3 m | 0/6 | 0/6 | 0/6 | 0/6 | 1.805% |
| Fixed cuts to 3 m | 0/6 | 0/6 | 0/6 | 0/6 | 1.721% |
| Two river sources by side | 0/6 | 0/6 | 0/6 | 0/6 | 1.699% |
| Two river sources by density | 0/6 | 0/6 | 0/6 | 0/6 | 1.699% |
| River sources and transverse pressure | 0/6 | 0/6 | 0/6 | 0/6 | 1.595% |
| Axial pressure across the section | 0/6 | 0/6 | 0/6 | 0/6 | 0.824% |
| Axial pressure in each strip | 0/6 | 0/6 | 0/6 | 0/6 | 0.871% |
| Axial pressure and stability | 0/6 | 0/6 | 0/6 | 0/6 | 0.646% |

## Recheck individual results

| Group | Eligibility | Observations | Intervals | Station pairs | Tally | Depth check |
| --- | --- | --- | --- | --- | --- | --- |
| Pier | [Decision tests](pier-decisions.json) | [All stations](pier-scores.json) | [Regional checks](pier-effects.json) | [QUAL pairs](pier-paired.json) | [QUAL totals](pier-qual.json) | [Layers](pier-contrast.json) |
| Location stress | [Decision tests](position-decisions.json) | [All stations](position-scores.json) | [Regional checks](position-effects.json) | [QUAL pairs](position-paired.json) | [QUAL totals](position-qual.json) | N/A |
| Marsh inventory | [Decision tests](marsh-decisions.json) | [All stations](marsh-scores.json) | [Regional checks](marsh-effects.json) | [QUAL pairs](marsh-paired.json) | [QUAL totals](marsh-qual.json) | N/A |
| Cross-channel pressure | [Decision tests](pressure-decisions.json) | [All stations](pressure-scores.json) | [Regional checks](pressure-effects.json) | [QUAL pairs](pressure-paired.json) | [QUAL totals](pressure-qual.json) | [Layers](pressure-contrast.json) |
| Limited stage range | [Decision tests](margin-decisions.json) | [All stations](margin-scores.json) | [Regional checks](margin-effects.json) | [QUAL pairs](margin-paired.json) | [QUAL totals](margin-qual.json) | [Layers](margin-contrast.json) |
| Wider stage range | [Decision tests](banks-decisions.json) | [All stations](banks-scores.json) | [Regional checks](banks-effects.json) | [QUAL pairs](banks-paired.json) | [QUAL totals](banks-qual.json) | [Layers](banks-contrast.json) |
| Competing arrivals | [Decision tests](front-decisions.json) | [All stations](front-scores.json) | [Regional checks](front-effects.json) | [QUAL pairs](front-paired.json) | [QUAL totals](front-qual.json) | [Layers](front-contrast.json) |
| Opposing currents | [Decision tests](counter-decisions.json) | [All stations](counter-scores.json) | [Regional checks](counter-effects.json) | [QUAL pairs](counter-paired.json) | [QUAL totals](counter-qual.json) | [Layers](counter-contrast.json) |
