# How long does an incoming river pulse last?

Three registered experiments, December 27, 2026 UTC. Local Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus earlier watershed repairs. Following Wilkins and Colusa downstream helps in November. April and the warmer months rule out a general change.

## First test at Freeport

Freeport discharge includes tidal flow. As in [the confluence study](../bay_confluence_20261227/README.md), subtract the mean arrival over the previous 25 hours from each delayed source before adding changes to the measured net discharge. Both source delays use the earlier reach and section estimates. The first two experiments stopped at Verona and Fair Oaks. The relay continues the Sacramento path through Wilkins Slough and Colusa successively as earlier information runs out downstream. There are no extra Feather or Bear increments.

- Mean holds the last complete Freeport average.
- Frozen continues the last observed Verona and Fair Oaks changes indefinitely.
- Pulse brings each change back to zero over 25 hours after its last measured arrival.
- Recent moves toward the change implied by the last 25 hours of readings at the source over the same interval.
- Relay carries the upstream signals before returning each path to zero change over 25 hours.

The transition length follows one averaging interval. It is an assumption about future inputs. We have no independently measured recession time. See the plans for the fixed cutoffs and the complete scores for raw persistence and each method's individual support.

Errors in m³/s on complete, common 25-hour blocks. Each cell gives RMS and mean absolute error. The 72, 708 and 102 six-hour starts overlap. Up to 13 complete blocks cover 325 hours, leaving the final 11 hours outside this comparison. None of the net estimates was negative. The last raw reading was negative on two warm and thirteen November predictions.

| Period | Blocks | Mean | Frozen | Pulse | Recent | Relay |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| April | 450 | 376.37 / 311.45 | 348.81 / 278.13 | 371.22 / 302.12 | 356.82 / 286.61 | 366.10 / 296.17 |
| May–October | 8,593 | 65.29 / 47.92 | 60.73 / 42.02 | 65.05 / 47.27 | 62.23 / 43.83 | 64.73 / 46.68 |
| November through Dec 3 | 738 | 154.52 / 121.91 | 159.33 / 119.05 | 153.85 / 119.96 | 156.91 / 119.39 | 152.90 / 117.81 |

For the second block only, relay RMS improved against frozen in all three periods, from 158.53 to 157.41, 15.00 to 14.63 and 52.58 to 49.71. April mean absolute error in that block rose from 118.43 to 122.87. During the warm months, RMS in blocks 3–6 rose from 40.85 to 47.41. None passes across seasons.

## What happened downstream?

Rerun the November 19 at noon UTC development case through December 3 at 08 UTC with Sturgeon's 553-channel hydraulic solver. Day 14 has 20 hours. These RMS errors in m³/s use the same quarter-hour timestamps per row as [the previously saved solutions](../bay_inlet_20261227/README.md). Only original and DSM2 share the archived input. Hold keeps each gauge's last reading. Revised upstream measurements may have been received later. This comparison cannot establish live skill or a competitive win.

| Site | Pairs | Original | DSM2 | Hold | Mean | Frozen | Pulse | Recent | Relay |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Freeport USGS | 1,328 | 218.46 | 218.46 | 152.91 | 109.01 | 113.70 | 103.75 | 105.44 | 94.03 |
| Sutter | 1,323 | 52.25 | 52.24 | 21.54 | 41.80 | 35.92 | 40.99 | 37.67 | 39.54 |
| Steamboat | 1,327 | 53.97 | 53.99 | 94.62 | 36.41 | 34.60 | 35.59 | 34.47 | 34.11 |
| Sacramento | 1,251 | 128.86 | 128.82 | 142.22 | 81.01 | 82.15 | 78.46 | 79.07 | 73.46 |
| Branches summed | 1,246 | 219.24 | 219.23 | 248.09 | 132.97 | 126.67 | 128.23 | 124.15 | 118.42 |
| First Mallard | 1,328 | 17.38 | 17.37 | 11.22 | 17.36 | 17.36 | 17.36 | 17.36 | 17.36 |

The relay cut summed absolute error from 100.77 under the mean and 102.46 under frozen to 90.90. Sutter still had 67 sign disagreements, against six under frozen and zero for holding. On days 3–5 Sutter sign disagreements increased by 6.94 percentage points against frozen and Freeport RMS increased 27.07%. The original input won the first two days at the split, 84.90 versus 137.17. First Mallard still had 1,151 sign disagreements. All 1,229 shared Freeport observations agreed. Keep the trials in research.

## Where did the water go?

The extra input over the fixed 25-hour mean was 5.14, 36.62 and 12.17 million m³ for pulse, recent and relay. Relative to the archived input they removed 176.08, 144.60 and 169.05 million m³. The extra water enters the solver once. The observed hydrographs and the invented extensions are tracked separately. Testing signed triangular tails at fractional delay knots recovered the analytic volume. Independently computed mean hydrographs match on the quarter-hour grid. Stored pre-issue discharge, volume and lateral inputs matched at all 2,065 times. All retained channel volumes stayed positive.

Use the same midpoint storage boundary and 0.6 solver weight as the earlier hydraulic study. The local residual RMS was 0.00727, 0.00870 and 0.00938 m³/s with absolute peak below 0.451. All passed the registered local gate. That does not establish a full Delta water budget.

## Reproduction

From the model root run `PYTHONPATH=python python -B tools/validation/bay_finite_wave_20261227/verify.py` in the project environment with NumPy. Keep the neighboring studies. In a fresh bounded research folder, launch `solve.py SNAP METHOD` using the original read-only nov19-frozen archive, matching native extension and the methods `pulse`, `recent` and `relay`. Each stops at hydraulic capture. The transport study uses separate runs. Compare the per-method receipts and the two score files.

The dedicated guest verified all 53 inputs before and after. Manifest SHA256 `579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d`, driver `e631cb5d35d28eea3bec73d253975c876cd83a28bdc916235cd43d725ece711a`, native `1570ea445cdcbcd2622dd22c73c901a0005afd3e8142ceff73384baed0629d29`. The parallel hydraulic studies took 162 seconds and peaked at 2,178,850,816 bytes. Both machines recomputed both reports. Guest verification including 82 regression tests took 15 seconds and peaked at 126,230,528 bytes.