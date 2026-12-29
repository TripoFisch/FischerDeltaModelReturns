# When the salt supply changes between tides

These are development replays at individual stations, using only measurements up to each forecast start. They test where to spend effort on the physical model. Neither the model nor the published forecast changed. Earlier readings come from revised archives. Availability on the issue date is an assumption.

## What improved at Port Chicago

The leading local predictor estimates how conductivity responds to a combined lunar and solar tide. It allows a new starting level only when the residual over the last 25 hours and a trend fitted over the prelaunch week point the same way. It uses the smaller of these two changes. That is the `tied_agreed` estimate in the [scores](envelope.json). The 0.46 solar-to-lunar factor is inherited from the earlier astronomical calculation. Port Chicago has no matched vertical current profile in this transfer.

The table gives 14-day RMS error in specific conductance, in µS/cm. Lower is better. Measurements are at the same times for each comparison. The hydraulic replay and DSM2 QUAL comparison are historical reconstructions. The new column uses the prior week at the same meter it predicts.

| Start in 2026 | Readings | Hold last | Hydraulic replay | DSM2 QUAL | Local estimate | Last day withheld |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Oct 3 | 1,274 | 3,867 | 2,865 | 2,864 | 1,834 | 1,872 |
| Oct 18 | 1,278 | 3,656 | 3,226 | 3,228 | 1,932 | 1,973 |
| Nov 2 | 1,290 | 3,793 | 2,540 | 2,543 | 2,246 | 2,277 |

Port Chicago improves in all three full windows. One five-day loss remains. Reducing the November verification readings by 3% reverses the full-window advantage. The perturbation is a sensitivity test, not an instrument specification. The location of this meter in the hydraulic network is uncertain.

The 43-station screen prevents interpreting these results as a general improvement. The local forecast beat the hydraulic run in 69 of 122 shared station launches, yet its mean error was 479 versus 426. Against QUAL it won 13 of 21 and eight of the 15 after dropping Port Chicago and Prisoners Point. The original hydraulic replay won 14 and ten. Both comparisons exclude Emmaton. [All groups and horizons](checks.txt) include separate counts outside the eight flagged gauges, with those eight alone and with only eligible fits. Missing launch observations are never set to zero.

[Prior matching](../bay_slough_physics_20261228/qual.py) verified exact equality of timestamps and station observations, and the [prior scoring mask](../bay_channels_20261229/regional_scores.py) takes a subset of those finite records. Equal counts therefore recover identical support. We require those counts and the baseline RMS at the same station, start and horizon before reusing the [published competitor errors](../bay_channels_20261229/physical-matched.csv). The earlier paired payload was not opened.

## What changed in the vertical tests

The second dataset uses approved USGS conductivity and measured currents at Bay Point, Van Sickle and Toland. A 14-day forecast starts at midnight UTC on day 15 of August 2021, January 2022 and August 2022. Only the first 14 days are used to fit the local response. Seven site launches had usable profile geometry. The target must have at least 80% support in both training and verification to enter its group. This yields six current, six lower, five upper and four signed lower-minus-upper comparisons. Only the three Bay Point launches also meet the full current, salt contrast and two-supply-probe requirement.

Bay Point has conductance sensors at four and 30 feet above bed. Van Sickle lacks supported upper measurements. Toland has uncertain upper sensor elevation and inversions. Its August 2021 prelaunch current has only 320 readings and its January lower series only 206, so each fails its own support gate. The August Toland salt scores still use a weak current fit. See [source definitions](../bay_forecast_layers_20261229/README.md). Errors are equally weighted by station and issue, never by the number of available days. Velocity is the mean square across both acoustic halves, square rooted. It does not measure channel discharge. The paired difference is signed, and the plateau diagnostic uses consecutive 100-sample groups ending with one partial group. No missing observations are imputed.

The [two distorted clocks](clocks.py) gave 9.48 cm/s for days 1–5, ahead of the astronomical stress fit at 11.63. By week two that reversed to 14.21 versus 11.95. Only 27 of 227 opposing-flow intervals were detected. Reversal times use the earlier common pairing with a 90-minute search and 0.02 m/s threshold against the plain seven frequencies. A missing reversal never receives a zero-minute error.

The [supply trend](reservoir.py) reduced the six lower-sensor errors from 2,569 to 1,722 µS/cm on average, improving all six. It adds the smaller agreed change and integrates a slope decaying over seven days. The upper and lower series are estimated independently. Six hours of simulated delay cost one lower-sensor win. A shared front, integrated water paths and alternative astronomical penalties all had specific losses. These are concentration and velocity diagnostics. They impose no volume or salt-flux conservation and cannot replace a transport calculation.

## Evidence

Each plan preceded evaluation of that question. Later questions use findings from earlier runs. The same episodes were already open, so success requires confirmation on new data. [Reproduction](reproduce.md) covers interrupted attempts, input scope, predictor hashes and public verification. [Input index](inputs.json) gives station identifiers and source receipts. [Compact checks](checks.txt) include all tested approaches, winners and losses. The profile JSON reports include each day, mean and shear errors, coverage, signed bias and timing. Regional reports use the previously matched 5-day, second-week and 14-day support. The reporting-delay regional challenge uses only the full window. Its error triples follow the verification multipliers 0.97, 1 and 1.03. For the gauge-only trials, the absolute forecasts are clipped to physical limits and variants ending in `_range` also use the earlier measured range.
