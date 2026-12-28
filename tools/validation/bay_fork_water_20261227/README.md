# How the tide travels past the Sutter and Steamboat entrances

Three registered studies on December 27, 2026 UTC. Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the earlier local watershed repairs. We repeated only the hydraulic part of the [November storm](../bay_november_20261227/README.md) to recover the water levels and areas on the same clock as the earlier discharges.

## The two measured levels

Start November 19 at noon UTC and end December 3 at 08 UTC, 332 hours later. Compare the mean water surface of both ends of channel 414 to CDEC Freeport and 421 to the Sacramento above the Delta Cross Channel. The two gauges use different references for elevation. Remove the paired mean at each one. A constant hold then has zero variation. Raw vertical offsets in the score file do not measure hydraulic bias. Earlier receipts cannot prove availability at issue.

RMS errors and fitted 12.4206-hour amplitudes in cm, after including a trend and the 23.9345-hour term in the fit.

| Case | Freeport RMS | Freeport amplitude | Sacramento RMS | Sacramento amplitude |
| --- | ---: | ---: | ---: | ---: |
| Measured | — | 15.04 | — | 20.16 |
| Hold last level | 18.97 | 0 | 21.41 | 0 |
| Original Sturgeon | 23.09 | 14.31 | 13.35 | 26.87 |
| DSM2 | 23.07 | 14.30 | 13.36 | 26.85 |
| Frozen | 13.48 | 16.66 | 13.70 | 28.43 |
| Relay | 11.88 | 17.93 | 13.73 | 28.86 |

Only the first two solver rows use the same archived forcing. Frozen extends the final observed Verona and Fair Oaks changes. Relay carries Wilkins and Colusa forward before returning to the previous mean. The [inflow study](../bay_finite_wave_20261227/README.md) details both assumptions. Freeport had 1,325 observations, Sacramento 1,267. The original Sturgeon tide peaked 0.30 and 0.52 hours early. Choosing a single endpoint shifted RMS between 21.82 and 24.72 cm at Freeport, and between 12.83 and 13.96 cm at Sacramento. There were no November water-level observations in this archive at the two sloughs themselves.

## The oscillating difference across the fork

There were 1,208 simultaneous pairs with both levels and all four discharges. Across those times the level difference had a semidiurnal amplitude of 11.93 cm. Sturgeon and DSM2 gave 18.80 and 18.81 cm. Frozen and relay gave 19.39 and 19.21 cm. These are variations around the mean difference. They give no absolute head slope. The original timing was within six minutes.

| Case | Sutter RMS in m³/s | False upstream samples | Sutter flow amplitude relative to observed | Steamboat RMS in m³/s | Steamboat amplitude relative to observed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sturgeon | 53.00 | 29 | 2.92 | 54.23 | 0.75 |
| DSM2 | 53.00 | 29 | 2.92 | 54.24 | 0.75 |
| Frozen | 35.88 | 6 | 3.51 | 34.48 | 0.89 |
| Relay | 39.71 | 67 | 4.02 | 34.15 | 0.96 |

Every false Sutter reversal in these runs occurred when the downstream gauge was rising. The original mean error in the oscillating level difference at those times was −24.05 cm. The Sutter gauge never reversed on this clock. Steamboat recorded 222 negative values. The tide in the level difference is already excessive, so this test cannot attribute the whole error to the local channels.

## Area and speed

Use transport flow averaged between ends and divide by the modelled mean cross section. Separate the oscillating discharge into mean area times velocity variation, mean velocity times area variation, and their centered product. For Sturgeon at Sutter, amplitudes in m³/s were 35.62, 5.28 and 1.50. At Steamboat they were 55.73, 7.03 and 2.68. The velocity term was more than twice each other term for both sites in all four runs. The phases differ, so adding the amplitudes directly gives the wrong answer. The full series and the fitted sine and cosine terms recombined within 0.000001 m³/s. This is a decomposition of model water. No observed November velocity was supplied.

## Reproduction

From the project root run `PYTHONPATH=python python -B tools/validation/bay_fork_water_20261227/verify.py` with NumPy and adjacent experiments. To extract in clean study space run `levels.py SNAP METHOD` on the same read-only nov19-frozen archive with methods `original`, `american` and `relay`, plus `holds.py SNAP/gauges.sqlite`. The output records contain hashes. The 53-input manifest, driver and native library match the receipts in the inflow study. Recorded discharge, volume and lateral water matched exactly. All newly saved areas and levels matched before issue. The local storage residual passed 0.01 m³/s RMS and 1 m³/s peak.

The guest ran three single-thread processes in 65 seconds with 2,096,500,736 peak bytes. The workstation and guest verified the scores. The guest ran 91 regression tests in the same check, taking four seconds and 101,318,656 peak bytes.