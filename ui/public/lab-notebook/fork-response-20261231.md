# Does the tide arrive late, or does local flow respond differently?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-response-20261231.html) · Forecast scoring · 2026-12-31 · completed

At both sloughs the strongest error in the twice-daily current remained in the flow relative to local water level. The two branches had opposite amplitude problems but led the measured response on both shared later starts.

## Question

Can a shared river-stage error explain the measured flow error after allowing for local stage transmission and flow relative to level?

## Method

Use only the same locked positions and ten station pairs. Compare Sturgeon, same-source DSM2, the paired split and the linked development trial. Require simultaneous flow and level at the site plus level at Freeport and SDC. Use both anchors separately, keeping the original coverage and the shorter November 19 interval.

Resolve complex semidiurnal flow as the product of anchor stage, local stage relative to that anchor, and discharge relative to local stage. Replace the three observed factors by the modeled factors in all six orders. Average each factor’s contribution and project it on the complete complex flow error. Repeat with a trend and solar component. Drop one contiguous day at a time to check sensitivity to sampling.

The initial summary writer encountered two identical column names for the reference station and its contribution. Keep both under distinct names and rebuild from the same locked arrays. Check synthetic isolated factors, the exact complex identity, station coverage and each omission decision.

## Measured

Coincident discharge and stage, complex amplitude and phase at the 12.4206 h period, sensitivity to removing a day or launch, signed contributions to squared tidal flow error and ordinary discharge error on the same matched clock.

## Results

Fifty of sixty station and start pairs had enough common readings. The 1,664 supported factor comparisons cleared the amplitude stability test. They reuse observations and are not independent votes. Only October 3 and November 19 had enough later Steamboat readings.

At Sutter and Steamboat the local flow-to-stage factor remained the largest contributor to later semidiurnal flow error in all four models. That result survived both anchors, both fits, the location alternatives, the old midpoint and removal of each single later launch. Neither anchor by itself could explain the contrast.

With the linked geometry at the operator location, the October 3 flow amplitude per metre of local stage was 1.16 times the measured response at Sutter and 0.72 at Steamboat. On November 19 the corresponding ratios were 1.13 and 0.59. The relative flow responses were about 84 and 87 minutes early in October and 22 and 27 minutes early in November.

Across all four later Sutter launches the original Sturgeon response per metre of tidal stage was 2.03 to 2.75 times the measured response. The linked geometry reduced the range to 1.13–1.61. At Ryer, Shag and Miner the same local dominance did not survive the full robustness test for the linked trial.

## Physics

These simultaneous flow and stage observations distinguish a common arriving wave from the local channel response. An error in the apparent local response can arise downstream, at a fork, through a missing volume exchange or from the station rating. It cannot identify a single missing connection or prove that a meter failed.

## Prediction

The signs suggest excess tidal response in one branch and a deficit in the other. The current peaks also occur too early relative to stage. The result concerns the principal twice-daily tide and does not explain all measured flow error.

## Decision

Keep the current forecast and clock. Examine how much of the branch error can be transferred conservatively between the two arms and how much requires a different shared response. Do not use an observed phase or fitted ratio to adjust a forecast.

## Limitations

Seasonal coverage is short. Phase estimates use absolute times on matched 15-minute samples. Removing a day tests sampling stability and cannot rule out a shared bias, an incorrect rating or a change in operator practice.

Both anchors respond to a common tide. The decomposition alone cannot establish causation. Signed contributions can exceed one when another component offsets them. Earlier gate-operation dates remain unresolved.

## Reproduction

Run decomposition.py on the previous six-date measurement archives and the 24 position records, then verify_response.py. The reproduction notes describe signed contributions and the uncertainty screen.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the current forecast and clock. Examine how much of the branch error can be transferred conservatively between the two arms and how much requires a different shared response. Do not use an observed phase or fitted ratio to adjust a forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-response-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-response-20261231.json)
