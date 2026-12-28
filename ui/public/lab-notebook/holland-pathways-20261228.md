# Does the island at Holland Cut separate the salt supplies to junction 97?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/holland-pathways-20261228.html) · Delta salinity · 2026-12-28 · completed

Dividing the mapped island changed Bacon Island error by less than 0.003 µS/cm.

## Question

Can a deep channel and a parallel route explain the mean salt surplus at Bacon Island?

## Method

Map 115, 117 and their junctions on the 10 m DWR bed and verify path continuity, splits and merges before selecting a topology. Use the elevation grid to estimate area and conveyance fractions, retain the common entry and exit budgets and existing historical stations. Compare neutral subdivision to physically unequal velocities over separated and connected sections with a terrain sensitivity. Preserve all salt in the network. Trace the resulting conductivity in 115, at junction 97 and at Bacon Island relative to a control. Keep the original branch labels. If the map contradicts two continuous paths, restrict separation to the documented divided part and state uncertainty.

## Measured

Compare matched whole-window errors, 25-hour blocks, lead bands, holding steady and the prior 25-hour mean. Require improved Bacon error on all starts, no station worse by over 1 percent, neutral agreement within 1e-5, no negative concentration or relative residual above 1 ppm. No adoption without robustness to terrain uncertainty and credible connections.

## Results

106 of 198 transects had a crest at or above +1 m and 62 reached +1.7 m. At the higher level the estimated west side held 47.2% of water and took 48.8% of throughflow.

Whole-period Bacon error was 44.63, 192.55, 123.73 and 171.21 µS/cm. The average error within each 25-hour block accounted for 98.6% to 99.8% of squared error.

Near slack the paths sometimes carried simultaneous opposite flows. Signed total water still agreed at every step. Neutral concentrations agreed within 1.2e-11.

## Physics

The divided troughs return to shared water. A separate western drainage ditch lies behind a ridge.

## Prediction

No division met the four-start rule. Holding the latest reading beat the model at Bacon on every start.

## Decision

Reject the change to operational salt transport. Trace actual water and salt at the adjoining junctions. Nothing was deployed.

## Limitations

The crest tests bracket exchange at fixed levels. The October and November 2 observer initially assumed a split was present. Both were rerun after correcting the missing-branch case.

Use the locally repaired historical baseline and the verified matched station arrays from bay_tidal_flux_20261228. September 3, October 3, November 2, 2026 336 h runs use observed future boundary conditions. November 19 is sparse and ends at 332 h. For marsh use only both November reserve cases. Require identical control water and starts before changing anything. Use no future sensor data to choose a parameter or update the state. No matched DSM2 salt forecasts. Preserve protected holdouts and live settings.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_fork_pressure_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Reject the change to operational salt transport. Trace actual water and salt at the adjoining junctions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/holland-pathways-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/holland-pathways-20261228.json)
