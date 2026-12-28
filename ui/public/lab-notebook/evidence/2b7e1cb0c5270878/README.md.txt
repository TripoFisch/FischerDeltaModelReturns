# Two routes from lower Sutter Slough

Two studies registered December 27, 2026 UTC. Channel 388 into Miner Slough carried the largest projected contribution to the modeled Sutter tide. A second channel, 382, connects Sutter to Steamboat. It contributed over half of Sutter's oscillation in each week while opposing the signal on the Steamboat side.

## Through the fork

We extended the [same storm budget](../bay_slough_prism_20261227/README.md) through nodes 300, 301 and 302. Each percentage describes a signed contribution in phase with the 12.4206-hour Sutter flow, relative to its amplitude. The projection is additive and permits negative contributions. It is a model diagnostic. No gauge measures all these exchanges.

| Sturgeon component | First 168 hours | Remaining 164 hours | Whole |
| --- | ---: | ---: | ---: |
| Channel 388 to Miner | 108.7% | 118.7% | 114.0% |
| Channel 382 toward Steamboat | 57.6% | 54.4% | 58.6% |
| Channel 378 oriented away from node 300 | −40.7% | −45.5% | −44.6% |
| Storage in 380 and 381 | −24.0% | −25.7% | −26.3% |
| Half the storage in 379 | −1.6% | −1.8% | −1.8% |

Each column uses its own tide fit. The small external and residual terms are in the score file. DSM2 gave 114.1% and 58.6% for the two main routes over the full record. Referenced to Steamboat instead, the flow out of node 304 into 382 contributed −61.2% in both models. The signed RMS water imbalance at five-minute resolution was 0.00110 m³/s in Sturgeon and 0.00014 in DSM2, with peaks below 0.069 and 0.00056.

The original Sutter discharge error was 52.25 m³/s RMS, versus DSM2 at 52.24 and holding steady at 21.54. Sturgeon and DSM2 fitted amplitudes of 32.60 and 32.58 m³/s, about 2.9 times measured. At Steamboat the RMS errors were 53.97, 53.99 and 94.62, with both fitted model amplitudes at 54.75 m³/s, about three quarters of the measured tide. All use the original quarter-hour clock and partial last day.

## Does equal stage explain the discrepancy?

At every branch end we reconstructed the water-filled area by integrating the section width up to the simulated water surface. We divided instantaneous flow by this area and computed velocity squared divided by twice gravity. We compared incoming and outgoing flow-weighted averages of that velocity head. This approximation assumes uniform velocity and uses the instantaneous Sturgeon endpoints. It cannot resolve cross-sectional velocity profiles.

| Node | Accepted five-minute steps | Excluded | RMS difference in cm |
| --- | ---: | ---: | ---: |
| 339 at Sutter entrance | 3,808 | 176 | 0.258 |
| 300 | 3,984 | 0 | 0.329 |
| 301 | 3,810 | 174 | 0.002 |
| 302 | 3,924 | 60 | 0.271 |
| 340 at Steamboat entrance | 3,914 | 70 | 0.229 |
| 303 | 3,893 | 91 | 0.002 |
| 304 | 3,409 | 575 | 0.086 |

All accepted endpoints at a node had the same surface elevation. No accepted positive change in head exceeded one centimetre. The check excludes nodes with a flow mismatch of at least one percent of incoming water at that moment. This excluded every false Sutter reversal at 339 where river flows or withdrawals prevented the test. At node 300 all 29 were supported and the RMS difference was just 0.058 cm. The registered screen does not support changing the junction equations on this evidence.

## Reproduction

Run `PYTHONPATH=python python -B tools/validation/bay_slough_energy_20261227/verify.py` in the Sturgeon 2.1.2 environment at `511623e1969e0cfd3aa880995c5d1310c82f4379` with earlier local changes. This covers the November 19 noon UTC issue through December 3 at 08 UTC in 2026. The historical receipts do not establish actual delivery times.

Regenerate with `capture_heads.py SNAP` in an empty bounded research folder on nov19-frozen. The 53 frozen files passed before and after, the entire solver digest and shared hydraulic observations agreed. The guest took 116 seconds with 755,318,784 bytes peak memory. The workstation and guest verified both studies and the two synthetic cases. The guest check included 117 tests in six seconds at 104,226,816 bytes peak.
