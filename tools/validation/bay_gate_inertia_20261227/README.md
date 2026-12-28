# Does avoiding a sudden reopening help Sutter?

Two studies registered December 27, 2026 UTC. Keeping the gate open through the preceding lull improved the discharge at the Delta Cross Channel a little more. Six extra false reversals at Sutter remained. This rules out a sudden change at issue as a sufficient explanation for those errors.

## Conditions at the start

The November 19, 2026 issue was at noon UTC. The most recent strong discharge through the gate was at 09:45 UTC. The archive changed the gate position at 10 UTC. Instead we kept its previous open setting until either 20 UTC, eight hours after issue, or 17:45 UTC, eight hours after that strong measurement. No future reading selected these cutoffs.

These are additional sensitivity runs on all 553 channels through December 3 at 08 UTC. The [prior wave study](../bay_gate_wave_20261227/README.md) supplied the archived control, the brief opening after issue and the matched DSM2 and hold references. All four cases share the original geometry and remaining inputs. The historical targets include a 98.5-hour gap and lack independent gate observations and verified receipt times.

## Root mean square errors

| Measure | Original | Reopen after issue | Continue to 20 UTC | Continue to 17:45 UTC |
| --- | ---: | ---: | ---: | ---: |
| Gate flow in first eight hours, m³/s | 186.32 | 69.82 | 57.77 | 168.28 |
| Gate flow across 934 pairs, m³/s | 36.66 | 19.17 | 17.79 | 33.64 |
| Gate flow on 21 strong readings, m³/s | 243.40 | 104.63 | 103.53 | 216.76 |
| Gate flow on 901 later quiet readings, m³/s | 3.29 | 3.29 | 3.29 | 3.29 |
| Gate level variation in first eight hours, cm | 3.23 | 12.38 | 12.66 | 7.76 |
| Sutter flow in first eight hours, m³/s | 26.41 | 50.24 | 49.51 | 33.24 |
| Steamboat flow in first eight hours, m³/s | 34.70 | 27.75 | 27.68 | 33.36 |

At the two ends of the gate channel, errors over the first eight hours were 57.08 and 58.55 m³/s for the longer extension and 165.76 and 170.87 for the shorter. Mean absolute error over both ends dropped to 55.52 for the longer test, versus 64.98 for reopening and 137.80 for the archive. The stage error grew. Using the earlier expiration preserved the original count of 29 false reversals at Sutter across the window but raised its RMS error from 52.25 to 52.35 m³/s. With the longer extension it was 52.68 and the count was 36. Both alternatives failed six overlapping comparisons against the control. Neither is accepted.

## Conservation and verification

Position and discharge first differed two hours before issue. All recorded water samples matched through the preceding strong measurement. Channel storage remained positive. The net volumes through the channel after issue were 2.411 and 0.429 million m³ respectively. Both gate budgets closed to 0.000336 m³/s RMS or better and peak below 0.021. The fork budgets were within 0.00507 RMS and 0.306 peak.

In the Sturgeon 2.1.2 environment at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the preceding local changes, use `PYTHONPATH=python python -B tools/validation/bay_gate_inertia_20261227/verify.py`. To regenerate, follow the wave study with `solve.py SNAP continuous` and `solve.py SNAP expire` in fresh bounded research space. All 53 historical files matched before and after. The two parallel hydraulic runs took 139 seconds, peaking at 1,412,046,848 bytes. Both machines verified the paired scores. The guest check included 115 tests in six seconds at 104,329,216 bytes peak.
