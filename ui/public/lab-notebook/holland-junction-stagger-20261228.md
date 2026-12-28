# Where do the side arms actually enter Holland Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/holland-junction-stagger-20261228.html) · Delta salinity · 2026-12-28 · completed

The two east arms meet Holland Cut at different places. Separating the mixing points made all four Bacon results slightly worse.

## Question

Does collapsing staggered arms into one mixed junction connect water across a ridge or at the wrong place?

## Method

Inspect the 2 m DWR grid in the full corridor from the divided reach through 99 and 97. Test connected bed paths at multiple levels, compare their meeting places with the mapped centerlines. If the model merges paths early, replace complete mixing at the junction with only the separation supported by the real geometry. Keep component discharge sums fixed at every end and the background net water and starting salt unchanged. Account for both signs of flow and the uncertain mobility across a low berm. Compare the four starts at the original gauges and simple references in the Holland study.

## Measured

No invented extra salt or off-river transfer. Withhold numerical testing if connectivity cannot be established. If a test is supported, require a neutral case within 1e-5, a positive inventory, full residual below 1 ppm, lower full-window Bacon RMSE on four starts without a station worse by over 1 percent, and robustness to uncertain exchanging water. Do not promote a local routing test without independent validation of the hydraulic split.

## Results

The two arm centers near the entrance were 815 to 898 m apart north to south. The model puts both at 99.

Full separation gave Bacon errors of 44.64, 192.57, 123.74 and 171.22 µS/cm. No station degraded by 1%.

The neutral case reproduced every original prediction. The tracer residual stayed below 0.04 parts per million.

## Physics

The arm order is consistent at all nine terrain cuts and water levels. The calculation passes excess water through a link with no added storage.

## Prediction

The separated case increased full-window error by 0.009 to 0.024 µS/cm. Half that transfer also lost on all four starts.

## Decision

Reject the routing change. Preserve the arm order for a future hydraulic test with travel time. Nothing was deployed.

## Limitations

The arm spacing is measured across the mapped openings. This is a mixing sensitivity with fixed discharge and no resolved water-level feedback.

Use only the pre-existing frozen controls. The early three calendar windows used observed boundary conditions. November 19 is sparse and runs to 332 h. Terrain is not a survey of current levee openings, barriers or water surface datum. No matched DSM2 salt series. Never alter live settings or open protected data.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_fork_pressure_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Reject the routing change. Preserve the arm order for a future hydraulic test with travel time.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/holland-junction-stagger-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/holland-junction-stagger-20261228.json)
