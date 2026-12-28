# Resistance from the mapped slough bends

Three studies registered on December 27, 2026 UTC. A modest increase in resistance through Miner Slough reduced Sutter error at both map resolutions on the November storm. Only one of 29 wrong-way readings disappeared. Applying the rule throughout the surrounding sloughs reduced aggregate error but made the Steamboat tide too weak. The Miner-only tests merit checking on other events. Keep existing operating settings.

## From a mapped turn to a model test

We used the archived lines for channels 375 through 390. All 16 matched the end nodes and passed the length checks. Along each channel we placed equally spaced chords at roughly five or ten nominal widths. The change of direction between successive chords supplies the loss coefficient already used by the layered model in `crates/fdmr-math/src/layered.rs`. Each channel keeps its original length and sections. We approximate a distributed loss by adding the sum of its bend coefficients times the initial hydraulic radius to the power 4/3, divided by twice gravity and length, to the square of Manning's roughness. The radius is the mean of the two initial area to wetted perimeter ratios.

| Miner channel | Model length in m | Mapped length in m | Nominal width in m | Original roughness | Five widths | Ten widths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 388 | 3,784 | 3,861 | 66.6 | 0.03000 | 0.03078 | 0.03038 |
| 389 | 2,752 | 2,839 | 60.0 | 0.03000 | 0.03370 | 0.03234 |
| 390 | 5,629 | 5,795 | 62.3 | 0.03000 | 0.03251 | 0.03152 |

This tests a physical sensitivity. The schematic lines have limited resolution and the existing roughness may already account for turns. Actual wetted width varies. A previous [uniform Miner trial](../scorecard_20261225/thirtieth/README.md) worsened the mean in December. The November 19 noon UTC event has positive initial model bias over its 332 hours. A change can help that bias and harm the December events.

## Paired errors on the November storm

The following are discharge RMS errors in m³/s on the exact same observed quarter hours through December 3 at 08 UTC. The last day has 20 hours. Original Sturgeon and DSM2 use the same archived external forcing. The bend sensitivities change the resistance including during spin-up. The table accompanies records of direction, absolute error, mean bias, stage variations, fitted tidal amplitudes and all four lead bands in `turns.json`.

| Station | Sturgeon | DSM2 | Hold | Miner 5 | Miner 10 | All 5 | All 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sutter | 52.25 | 52.24 | 21.54 | 50.73 | 51.33 | 49.23 | 50.31 |
| Steamboat | 53.97 | 53.99 | 94.62 | 53.98 | 53.97 | 52.55 | 53.45 |
| Sacramento above the gate | 128.86 | 128.82 | 142.22 | 129.85 | 129.45 | 133.69 | 130.98 |
| Sum of these three | 219.24 | 219.23 | 248.09 | 219.04 | 219.11 | 218.42 | 218.86 |
| Freeport | 223.32 | 223.32 | 157.48 | 223.30 | 223.31 | 223.21 | 223.27 |
| Georgiana Slough | 28.29 | 28.35 | 23.56 | 28.44 | 28.38 | 29.04 | 28.61 |
| GES | 108.96 | 108.88 | 200.64 | 109.69 | 109.39 | 112.67 | 110.59 |
| Delta Cross Channel | 36.66 | 36.64 | 36.85 | 36.66 | 36.66 | 36.66 | 36.66 |
| First Mallard | 17.38 | 17.37 | 11.22 | 17.38 | 17.38 | 17.38 | 17.38 |

At Sutter, Miner alone reduced mean bias from +28.56 to +26.93 and +27.58 m³/s. Mean absolute error fell from 43.43 to 41.95 and 42.53. The tidal amplitude ratio fell from 2.90 to 2.79 and 2.83. Both spacings stayed within the neighboring loss limits. Both still lost to holding the last Sutter reading.

Across the wider network the Steamboat ratio dropped from 0.754 to 0.709 and 0.741. That tide was already weak. The five-width network test increased Steamboat flow error on days one and two by 5.62%, above the five percent limit. The full-network alternatives fail the selection rules.

## Reproduction

Use `PYTHONPATH=python python -B tools/validation/bay_slough_bends_20261227/verify.py` in the Sturgeon 2.1.2 environment at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the preceding watershed work. The three synthetic checks cover straight, reversed, rotated, right-angle and degenerate paths. Recreate the subset with `lines.py PATH_TO_AMBER24_EXTRACT_ZIP` in an empty directory. The original archive hash must match the earlier marsh study. The geometry and gauge archives have no confirmed as-of receipt for this test.

For the four altered cases use `solve.py SNAP MODE` on nov19-frozen with `miner5`, `miner10`, `slough5` and `slough10` in fresh isolated research space. The 53 frozen inputs matched before and after. The control is the [original gate replay](../bay_gate_wave_20261227/README.md). The four parallel jobs took 91 seconds with peak memory of 2,790,187,008 bytes. Initial stored levels and volumes matched the prior control on the original subset. Volumes stayed positive. Every fork budget had RMS residual below 0.0069 m³/s and peak below 0.423. The lower Sutter budgets stayed below 0.00112 RMS and 0.068 peak. The desktop and guest verified the results. The guest ran 118 tests in four seconds at 108,236,800 bytes peak.
