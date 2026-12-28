# Can the river current drive local separation at the two slough entrances?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/slough-planar-momentum-20261228.html) · River budgets and transport · 2026-12-28 · completed

Horizontal acceleration has a bigger effect at the Sutter entrance at typical flow.

## Question

Does horizontal momentum change the pressure seen by each branch on a real mapped bed?

## Method

Use the DWR 10 m DEM and actual angle of each fork to construct a local two-dimensional free surface diagnostic for each entrance. Compare flowing to static water and symmetric to real geometry when feasible. Test representative low, typical and high-flow or reversal snapshots chosen only by historical model forcing. Hold the branch discharge to separate loss and entrance effects or state explicitly which stages are prescribed. Compare near-bank stage, velocity and momentum to the incoming flow and centre, with grid or depth sensitivity. Verify lake at rest, mass, stable boundaries and non-negative depth. Treat approximate datums, unresolved mixing and open boundaries explicitly.

## Measured

A credible separation test needs a robust velocity and head difference under a numerical sensitivity and small water imbalance. No promotion from prescribed discharge. A future coupled test must predict the two slough flows and preserve main river skill without using later measurements. Inconclusive and failed runs remain in the notebook.

## Results

The public DWR 2 m bed supplied the entire wet mesh. We used 6 and 8 m cells, four approach states and paired simulations with and without advective acceleration.

At the 6 m resolution the water 85 m along Sutter sat 4.00 mm below the center with full momentum and 0.22 mm below without advection. At Steamboat the corresponding drops were 0.49 and 0.30 mm.

The high-flow difference at Steamboat changed sign between meshes. The 32 steady comparisons kept positive depths, preserved rest and had volume drift below 0.0001 m³.

## Physics

On a fixed wet bed, the free surface drops as the water turns into Sutter. The result at Steamboat is much more sensitive to the mesh.

## Prediction

The river and slough discharges were prescribed. This cannot demonstrate improved gauge forecasts.

## Decision

Retain the two-dimensional calculation for diagnostics. Require a flow prediction before promotion. Nothing was deployed.

## Limitations

The two actual forks and motionless water served as controls. We did not simulate a symmetric channel. The artificial edge conditions, fixed bed and missing vertical shear limit interpretation.

Use the November 19 2026 noon UTC through December 3 08 UTC historical water records in bay_november_20261227 and bay_fork_water_20261227, their SHA-256 receipts, the same-clock discharge readings in bay_clock_20261227, and the earlier channel-map receipt. Use no later observations for tuning or state updates. Diagnostic replay, no live skill inference. Do not open the protected archive. No observations of pressure at the mouths. Do not deploy.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_fork_pressure_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Retain the two-dimensional calculation for diagnostics. Require a flow prediction before promotion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/slough-planar-momentum-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/slough-planar-momentum-20261228.json)
