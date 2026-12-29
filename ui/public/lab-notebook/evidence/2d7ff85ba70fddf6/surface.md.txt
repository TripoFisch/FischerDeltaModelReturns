# Why the shoreline needs a water budget

**A good tide-height score can hide impossible water storage.** The simplest calculation lets surface height move over a fixed area. At low water some nominal cells then contain negative water volume. In the continuous ordinary replay with the historical effective opening the three gauges scored 5.78 cm, but the implied deficit reached **95.22 million m³**. At high water the calculation also missed up to 49.01 million m³ over newly flooded flats. Its near-perfect linear volume residual describes an unphysical storage law.

## Let the tide expose the flats

[The moving shoreline calculation](littoral.md) passes momentum through the deeper connected channels and stores a variable amount of water on surrounding flats. Each flat belongs to one connected owner by a water path. A 3 m depth limit leaves 186.43 km² with its own momentum, or 59.4% of the surveyed mean-level basin. At 4 m the mobile area falls to 164.63 km². The remaining area continues to store and release water. The three sensors lie within the mobile domain in both cases. Their block centres are 69–135 m from the actual locations at 200 m spacing and 33–64 m away at 100 m.

The first three errors are centimetres RMS at the individual stations over the **fully supported ordinary interval**. The three right columns average each period's three station errors equally. All rows use 300 s updates and the same measured outside level. The old interval includes a gap before the first outside reading. It tests sensitivity to initialization and has no vote in selection. [The original network](pathways.md) gives 54.20 cm during ordinary tides and 49.14 cm in Storm Pia.

| Storage and opening | Binnen | Stavenisse | Marollegat | Ordinary | Pia | Old interval |
|---|---:|---:|---:|---:|---:|---:|
| [Fixed storage, original](plane-continuous-300.json) | 28.60 | 29.91 | 34.76 | 31.09 | 33.40 | 31.29 |
| [Fixed storage, effective](plane-continuous-300.json) | 3.01 | 4.97 | 9.37 | 5.78 | 39.08 | 6.24 |
| [Fixed storage, surveyed](plane-continuous-300.json) | 13.43 | 12.87 | 16.57 | 14.29 | 33.46 | 14.41 |
| [3 m mobile core, original](coast-continuous-300.json) | 26.56 | 27.38 | 31.67 | 28.54 | 32.95 | 28.73 |
| [3 m mobile core, effective](coast-continuous-300.json) | 3.41 | 4.32 | 7.14 | 4.96 | 36.11 | 5.66 |
| [3 m mobile core, surveyed](coast-continuous-300.json) | 11.46 | 9.88 | 12.15 | 11.17 | 31.36 | 11.37 |
| [3 m core, 100 m mesh, surveyed](tightgeometry-continuous-300.json) | 10.98 | 9.19 | 11.12 | 10.43 | 31.49 | 10.66 |
| [4 m core, original](depth-continuous-300.json) | 27.01 | 27.95 | 32.58 | 29.18 | 33.12 | 29.38 |
| [4 m core, effective](depth-continuous-300.json) | 3.83 | 4.13 | 7.36 | 5.10 | 35.68 | 5.76 |
| [4 m core, surveyed](depth-continuous-300.json) | 12.01 | 10.54 | 13.21 | 11.92 | 31.20 | 12.11 |

The [original dimensions](../bay_dutch_20261229/zeeland.md), surveyed aperture with the existing 0.82 multiplier, and historical effective aperture without that extra contraction have different physical meanings. Passing the flow through the effective area improved ordinary-tide agreement to **4.96 cm** but increased one [Pia station error](coast-pia-300.json) by **13.91%** relative to the original network. This broke the five-percent station limit. The alternative closure times in [the storm test](pia.md) remained outside selection.

## Which numerical checks passed?

The registered choice was the 3 m mobile core with the surveyed opening. The [independent mesh repeat](surface-refinement.json) moved the mean by at most 0.74 cm and any station by at most 1.04 cm. Halving the 200 m solver's time step gave 11.15 cm on the [ordinary clock](coast-continuous-150.json) and 31.14 cm during [Pia](coast-pia-150.json). The closure started at 19:20 UTC in the 300 s run and 19:17:30 in the 150 s run. The seal had zero leakage. On the two primary periods, both spacings and steps gave a positive minimum cell volume, no negative gate work to numerical precision and net volume drift under 0.000002% of a representative tidal exchange. These are checks on the calculation. [The 4 m cases](depth-ranking.json) test an alternative physical assumption.

A [storage iteration comparison](iteration-check.json) found the accelerated and reference solutions within 0.000000037 m at each station. Acceleration reduced the average iteration count from 18.24 to 8.73 in that repeat. [The tolerance and fallback rules](acceleration.md) preserve the water balance.

## Important unresolved current speeds

Convergence of water heights leaves a substantial question about currents. The fastest interior face in ordinary tides reached 5.10 m/s on the [200 m grid](coast-continuous-300.json) and 10.08 m/s at [100 m](tightgeometry-continuous-300.json). During the storm the corresponding maxima were 6.21 and 9.78 m/s. These are computational extremes. We did not measure the velocities. The changing values warrant locating the faces and checking the submerged connections, entrance distribution and rapid release from attached storage before using this calculation for particle, salt or sediment transport.

Even the highest water needs timing context. At Binnen in Pia the 200 m model's two-day maximum was within 1 mm of the measured maximum. It occurred **25 hours 20 minutes too early**. At the actual peak time the prediction was 11.69 cm low. The [matched report](coast-pia-300.json) gives the values and times. The signals support testing a revised storage and pathway model, with operating decisions and current estimates still withheld.
