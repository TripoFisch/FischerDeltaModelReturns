# Is the apparent salt delay coherent along connected waterways?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-clock-reaches-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The model brings the conductivity peak to Emmaton too soon relative to Sherman Island. The same clock adjustment that helped at Emmaton made the timing worse at Sherman Island.

## Question

Does the modeled tide arrive at different times from the observed wave along the same connected channels, and does the prelaunch shift anticipate those differences?

## Method

Use the six previously opened hydraulic reconstructions and 43 station positions only. Recover routes from the earlier aligned reach graph and report ordered station pairs along connected waterways. Before opening new diagnostics freeze the routes and eligibility from geography alone. Include the western Delta and both main river arms, station offsets and uncertain locations. Do not infer direction from correlations.

Use only locked historical model and timing estimates and the original measured records. Compare the first five days, remaining days and prior three cycles separately. Measure timing with a joint harmonic regression including mean, trend, daily and semidiurnal waves, and an independent cross correlation of centered increments. Compare unshifted, shifted and guarded hydraulic signals. Require 80 percent coverage on measured comparisons. Report amplitude and uncertainty from leaving out a lunar day. Do not rely on a phase estimate where the associated oscillation is weak.

Record the sign, magnitude and consistency of station and reach differences. Distinguish common phase drift from a change in travel between stations and review timing against the known channel and bank offsets. No station moves, physical adjustments, new source periods or best-lag forecasting.

## Measured

Reach distances, phase differences and amplitudes, timing ambiguity, sign consistency and both date groups.

## Results

The geographic replay reproduced 3,096 previous network distances, including repeated station pairs. Of 23 selected routes, Sherman Island to Emmaton spans 2.59 km on channels 434 and 495. The current Sherman Island sample has no same-code anchor in the previous map comparison.

Across five stable starts, the measured Emmaton peak followed Sherman Island by 22 to 96 minutes over the first five days. The raw reconstruction ranged from 21 minutes earlier to four minutes later. After day five the measured delay was 60 to 109 minutes while the modeled peak arrived one to seven minutes earlier. An independent comparison of changes gave 60 to 90 minutes later in the measurements and zero to 15 minutes earlier in the model on those later windows.

The timing error between those two gauges averaged 60.8 minutes in the continuous control and 28.2 after checking the proposed change against the station estimate. At Emmaton alone it fell from 80.4 to 42.9 minutes across six starts. At Sherman Island it rose from 13.8 to 29.1 minutes. The shift had the wrong direction there on all three nonzero five-day proposals.

Only 93 of 213 eligible five-day station starts and 57 of 106 reach comparisons survived the common stability tests. The moving agreement method reduced average timing error from 64.2 to 57.3 minutes at stations and 50.6 to 41.8 on routes. The earlier route group improved from 58.5 to 43.5 while transfer improved only from 39.8 to 39.4.

The station check worsened five-day differential timing between Collinsville and Antioch from 10.6 to 14.3 minutes and between Antioch and Jersey Point from 16.2 to 19.3. After day five it reduced mean reach error from 44.7 to 41.7 minutes over the 53 stable comparisons.

## Physics

The signal is conductivity. A peak can be carried by a different parcel of water, distorted by mixing, or measured closer to a bank. The timing differences cannot be used as a direct gravity-wave velocity.

## Prediction

These measurements diagnose timing on historical simulations. Small differences on transfer routes and sparse stable samples limit conclusions. Unstable gauges are explicitly retained in the evidence.

## Decision

Check the Sherman Island and Emmaton positions and nearby branches before changing travel time or mixing. Retain the original solver. Avoid treating an average improvement as evidence at every station.

## Limitations

Conductivity varies with both mixing and advection. A traveling salt signal alone cannot diagnose water-surface wave propagation. Historical forcing can use information after issue.

## Reproduction

Rebuild the 23 routes and run the paired harmonic and increment checks. Six synthetic checks passed. Two independent computations produced identical routes and all five timing products.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Corrected tie ordering of gauges coinciding with end nodes to reproduce the earlier one-centimetre minimum edge before freezing geographic comparisons.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-clock-reaches-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-clock-reaches-20261230.json)
