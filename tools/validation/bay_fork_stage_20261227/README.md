# Why the Sutter flow reversals matter

Two studies on December 27, 2026 UTC at local Sturgeon 2.1.2 revision `511623e1969e0cfd3aa880995c5d1310c82f4379` with earlier watershed work. These are the original [December hydraulic runs](../scorecard_20261225/thirtyfirst/README.md). The comparisons are historical. No model change or new forecast was made.

## The water rose while Sutter kept flowing downstream

We matched both gauges, all three sensors and both models on 576 quarter hours during December 5–10 and 993 during December 15–25, 2026 UTC. Sixty-three later timestamps lacked matching sensors. The CDEC station archive uses fixed Pacific standard time and the [earlier extraction](../watershed_flow_20261227/README.md) converted it to UTC. The recorded cubic feet per second, feet per second and feet were converted to SI units. Sensor 20 matched the archived flow measurements within 0.00001 m³/s. Sensor 21 is a velocity measurement. Discharge and velocity may depend on each other.

All 1,569 Sutter discharges and velocities were positive. Of 334 Sturgeon predictions of upstream flow, 333 had measured stage 15 minutes before and after. Stage rose across 323 of those intervals, fell across eight and did not change across two. DSM2 predicted upstream flow 330 times. These are counts of quarter hours. Several successive errors can describe one event.

| Site and period | Measured velocity below zero | Measured discharge below zero | Signs disagree | Sturgeon below zero | DSM2 below zero |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sutter, early | 0 | 0 | 0 | 99 | 95 |
| Sutter, later | 0 | 0 | 0 | 235 | 235 |
| Steamboat, early | 90 | 103 | 13 | 180 | 180 |
| Steamboat, later | 253 | 274 | 21 | 335 | 335 |

Reversals are real at Steamboat. Both indicators were positive during 82 of the Sturgeon upstream predictions in each period. Sutter flow and velocity correlated at 0.977 and 0.980. With speed at least 0.05 m/s the median absolute flow divided by speed was 251 and 249 m² there, compared with 270 and 272 at Steamboat. These ratios cannot measure the surveyed area because velocity is sampled at an index location.

## Where the tide goes wrong

We fitted the same trend and two harmonics to each series on the common clock. The table shows the 12.4206-hour component. Nearby frequencies cannot be separated over these short intervals. The last two columns divide modelled discharge amplitude by the measured amplitude.

| Site and period | Measured level amplitude (m) | Measured velocity (m/s) | Measured flow (m³/s) | Sturgeon ratio | DSM2 ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sutter, early | 0.173 | 0.051 | 9.63 | 5.26 | 5.25 |
| Sutter, later | 0.183 | 0.058 | 12.11 | 4.71 | 4.71 |
| Steamboat, early | 0.197 | 0.239 | 65.44 | 1.08 | 1.08 |
| Steamboat, later | 0.202 | 0.265 | 74.82 | 0.98 | 0.98 |

Sutter's simulated flow crest came 1.81 and 1.41 hours early in Sturgeon and 1.78 and 1.38 hours early in DSM2. At Steamboat Sturgeon was early by 0.41 and 0.52 hours. The two local measured levels differed in their oscillating component by about 5.4 cm amplitude both times. Each mean was removed separately, so no absolute gradient follows. The model archive includes discharge only at these stations. Without matching model levels, the experiment cannot distinguish an incorrect water-level tide from an incorrect response to it. Do not change the channel resistance or suppress reversals.

## Reproduction

From the model root with NumPy run `python -B tools/validation/bay_fork_stage_20261227/verify.py`. Preserve the neighboring field and scorecard files. The JSON records the clock, digest of each source, amplitudes, counts and ratios. The workstation and research guest reproduced the diagnostics. Guest verification including 91 regression checks took six seconds with peak memory of 99,680,256 bytes.