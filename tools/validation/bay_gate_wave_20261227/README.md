# What happens upstream when the gate opens?

Three studies registered December 27, 2026 UTC. We reran all 553 channels with the archived settings, a brief opening for eight hours after issue and an opening held through the entire event. The brief opening brought the observed pulse much closer. It also pushed water the wrong way at Sutter and made local water levels worse. Both changes remain research cases.

## Flow error on the same observations

The table reports root mean square discharge errors in m³/s. The first two models share archived boundary inputs. The last two Sturgeon cases change one of those inputs. The hold uses the last station reading. The sample spans November 19 at noon UTC through December 3 at 08 UTC, with a partial last day.

| Station or period | Pairs | Sturgeon | DSM2 | Hold | Eight hours | Held open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Delta Cross Channel | 934 | 36.66 | 36.64 | 36.85 | 19.17 | 174.88 |
| First eight hours there | 31 | 186.32 | 186.16 | 186.60 | 69.82 | 69.82 |
| Strong flows there | 21 | 243.40 | 243.22 | 243.64 | 104.63 | 55.14 |
| Quiet readings after the gap | 901 | 3.29 | 3.30 | 4.68 | 3.29 | 177.53 |
| Sutter | 1,323 | 52.25 | 52.24 | 21.54 | 52.70 | 57.53 |
| Steamboat | 1,327 | 53.97 | 53.99 | 94.62 | 53.80 | 46.68 |
| Sacramento above the gate | 1,251 | 128.86 | 128.82 | 142.22 | 128.65 | 143.33 |
| Sum of these three | 1,246 | 219.24 | 219.23 | 248.09 | 219.19 | 213.35 |
| Georgiana Slough | 1,328 | 28.29 | 28.35 | 23.56 | 28.05 | 26.26 |
| GES | 1,171 | 108.96 | 108.88 | 200.64 | 108.98 | 93.49 |
| Freeport | 1,229 | 223.32 | 223.32 | 157.48 | 223.33 | 222.08 |
| First Mallard | 1,328 | 17.38 | 17.37 | 11.22 | 17.38 | 17.36 |

For the opening at issue, the first eight hours of mean absolute flow error at the gate improved from 137.80 to 64.98 m³/s. RMS errors at its two ends were 69.36 and 70.37 m³/s. The gain survives either choice of endpoint. Over all pairs mean absolute error fell from 7.70 to 5.31 m³/s. The 98.5-hour gap starts after the large readings. No observed gate schedule justifies the imposed cutoff.

## Why the local gain fails the broader check

Over the same eight hours, RMS error in water-level variation at the gate rose from 3.23 to 12.38 cm. At Sutter, flow error rose from 26.41 to 50.24 m³/s. Six of the 27 readings gained a direction error. Across all times, false upstream readings at Sutter rose from 29 to 36 and to 88 with a sustained opening. Its semidiurnal flow amplitude grew from 2.90 to 2.97 and 4.18 times measured. Steamboat went from 0.75 to 0.76 and 1.03. The short opening exceeded the loss limit on six overlapping comparisons. The long opening did so on 25. The results file records every station and period, including stage after subtracting each period's mean difference. Some short windows have few samples.

## Water budget and reproduction

Both altered runs first changed flow five minutes after issue. Net transport at the channel midpoint went from −2,921 m³ to 2.17 million and 121.95 million m³. Storage stayed positive. All three runs passed the local water checks. Channel 365 had a maximum RMS imbalance of 0.000322 m³/s after rounding up and a peak below 0.019. The fork had a maximum RMS of 0.00806 and peak below 0.426. Local closure alone cannot validate the gate choice.

Use `PYTHONPATH=python python -B tools/validation/bay_gate_wave_20261227/verify.py` in the local Sturgeon 2.1.2 environment at `511623e1969e0cfd3aa880995c5d1310c82f4379` with earlier watershed changes. Re-extraction requires the [gate archive](../bay_cross_channel_20261227/README.md), [fork control](../bay_fork_water_20261227/README.md) and original nov19-frozen snapshot. In an empty bounded research folder run `solve.py SNAP MODE` once for each of `control`, `brief` and `held` using the same native build as the fork study. The 53 inputs passed before and after. All previous control flows, channel volumes, local inputs and recorded surface levels matched exactly, including all pre-issue samples of the two altered runs. The three parallel solves took 149 seconds with peak memory of 2,195,185,664 bytes. The local check and guest check agreed. Guest verification with 115 tests took six seconds and peaked at 106,270,720 bytes.
