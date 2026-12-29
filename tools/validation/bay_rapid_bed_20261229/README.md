# The same depth law cannot describe every rough channel

We ran Sturgeon's existing wide-channel calculation on measured flows in the Tsinghua University physical flume. An obstacle can impede flow in two different ways. Water may have to climb over it, or may accelerate through open gaps around it. One measured depth at a known flow does not tell us which behavior dominates.

[Chen and colleagues](https://doi.org/10.1029/2024WR039242) tested gravel, boulders, weirs, wood and transverse stones. The [archived workbook](https://doi.org/10.5281/zenodo.13980276) supports 175 runs over 44 bed arrangements matching the 0.8 m channel. Individual obstacle names are missing, so the comparisons use bed numbers and do not label a particular block as a weir, log jam or boulder field.

## What changed the answer

**With no reference reading on the new bed**, the original Manning calculation with resistance fitted on the first 11 setups missed measured depth by 14.10 mm on the other 33. A model using measured variation across the bed reduced that error to 11.82 mm. It won on 18 beds and lost on 15. In a paired resampling of whole beds the estimated 2.29 mm reduction ranged from a loss of 2.01 to a gain of 6.21 mm. The average conceals a substantial loss on the first test block.

**With one reference reading**, a depth law appropriate to shallow obstacle flow worked much better on average. These are root mean square depth errors in millimetres over the same 99 higher-flow observations. Smaller is better. The effective-crest calculation and the geometry-based blend were exploratory alternatives after seeing the earlier losses.

| Method using the lowest flow as reference | All 33 beds | Beds 12–20 | Beds 21–26 | Beds 27–44 |
|---|---:|---:|---:|---:|
| Standard Manning | 12.04 | 3.50 | 23.06 | 9.07 |
| Shallow obstacle law | 6.26 | 7.44 | 8.56 | 4.44 |
| Effective crest | 6.45 | 8.81 | 3.07 | 5.86 |
| Smooth blend from two bed surveys | 5.11 | 6.18 | 4.41 | 4.72 |

**With two reference readings**, a local power law with less weight on uncertain estimates reduced higher-flow error from 9.89 to 3.62 mm. That comparison uses 66 targets because the second calibration costs a reading on each bed. It still lost on beds 12–20. Reversing the extrapolation toward lower flows gave 4.03 against 7.42 mm and the same block failed.

These are physical tests with prescribed flows. They do not measure forecast accuracy and do not warrant a production change. A useful next test is whether earlier field measurements can identify where to keep the standard law. Channel width varies in real rivers and survey crews may work at different sections. We cannot use the fixed-width experiment as evidence of accuracy in the Bay.

Read [the measurement and model guide](methods.md), [the pre-comparison lock](prior.json), [the original source receipt](sources.json) and [offline verification](reproduce.md). The individual plan files distinguish initial tests from exploratory follow-ups.
