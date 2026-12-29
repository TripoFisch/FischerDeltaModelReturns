# Measured compound-channel flows

**What changes when a river spills onto a slower floodplain?** At Wallingford, a steady two-part channel with momentum transfer recovered the measured water depth at larger discharges substantially better than the current fitted area curve. Inside the measurements the fitted curve usually held up better. A different rough surface and the steep Newcastle flume exposed limits in the proposed physics.

This is a comparison with real laboratory measurements. It cannot tell us how well a Bay forecast will predict tomorrow's discharge. Each test supplies the measured discharge and asks how much water area it requires, or supplies the measured depth and asks how much flow the section carries. Missing rain, upstream release errors, sediment and timing are outside this check.

## What worked

Smaller root mean square errors are better. Depth is maximum depth in the surveyed cross-section, in millimetres at laboratory scale. The stock code predicts area and width. We derived its equivalent depth by inverting the same surveyed area relation for every method. The speed column is the relative error in discharge divided by area. It shares the depth measurement and is not an independent velocity sensor.

| Test and number of measurements | Reference depth | Candidate depth | Reference speed | Candidate speed |
| --- | ---: | ---: | ---: | ---: |
| Larger flows at Wallingford, 63 | Sturgeon 13.79 | Core and banks with exchange 4.03 | 7.04% | 2.76% |
| Every fourth flow at Wallingford, 48 | Sturgeon 2.47 | Same exchange 2.81 | 2.20% | 2.30% |
| Larger flows, same 63 | Sturgeon 13.79 | Continuous join above known flows 3.73 | 7.04% | 2.49% |
| Seven other Wallingford geometries, 138 | Divided banks 8.02 | Exchange 3.40 | 7.30% | 4.63% |
| Northern Ireland scale models, 20 | Divided banks 2.49 | Exchange 2.37 | 5.88% | 5.19% |
| Newcastle larger flows with working stock fits, 10 | Sturgeon 5.76 | Exchange 2.69 | 5.30% | 2.71% |

Different tests reuse measurements. These counts must not be added as independent evidence. We compared the same rows within each line. The [methods and exceptions](methods.md) explain the splits and the unsupported fits.

## Why we stopped short of changing the model

- The continuous join kept every one of the 42 genuinely in-range withheld values unchanged. Six additional points in that systematic split sit above their highest retained flow. On the high-flow split a rough bank still missed width by 0.195% versus 0.178%. Small in absolute terms, that exceeds the registered tolerance.
- A separate obstacle-drag calculation got the overall high-flow depth error down to 2.75 mm. It also reached the fitted exchange limit in 255 of 256 repeated calibrations. That is evidence of an unresolved parameter. In particular it did poorly at the asymmetric flume.
- The independent Northern Ireland symmetric and asymmetric sections disagreed. The six Newcastle tests include gravel and supercritical flow. Their published resistance law with our exchange calculation still overpredicted discharge, especially on steep gravel.
- A software failure **is** directly reproducible. A perfectly constant width and a strong change in how area grows with flow can produce division by zero when the hinged fit reports its score. The [review patch](constant-width.patch.txt) fixes the diagnostic. It rescued three real fit attempts and 33 synthetic attempts without changing the geometry of any working comparison. The [Bay audit](bay-audit.json) found only one full measurement set large enough to fit offline. The occurrence rate in live Bay data is unknown.

The patch is an isolated candidate, with [tests](flume_guard.py). No production code or public score changed. See [replay instructions](reproduce.md), the [document receipt](source-wark.json) and [checksums](receipts.json).
