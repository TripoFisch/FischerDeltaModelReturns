# How fast is the river crossing each slough entrance?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/slough-approach-head-20261228.html) · River budgets and transport · 2026-12-28 · completed

The Sacramento approaches both forks at about 0.45 m/s. Sutter goes wrong near slack water.

## Question

Can main river speed, local acceleration and pressure across the bend plausibly affect the two differently?

## Method

Compare signed upstream and bypass discharges at both fork nodes divided by area. Prefer synchronized endpoint area if recoverable, also report reach area as a proxy. Give median and tails of speed, direction and velocity head U²/(2g). Compute the head difference associated with a change of speed, separate from the full velocity head. Determine bank side and local signed curvature along the main channel using the archived map. Report a first-order bend head for the branch bank relative to midstream, with sensitivity to the measuring distance. Compare to the modelled stage difference along the entire slough reach and to times of right and wrong flow direction at both stations. Check the same times with DSM2. Distinguish observed flow from simulated speed. No free coefficients or tuning.

## Measured

Reject any vacuum inference from speed alone. Document sign and scale, uncertainty, gauge support and the relative roles of head, inertia and loss. Reject quantitative attribution from a sign alone or if curvature changes sign with scale. Do not add a pressure correction based on this screen.

## Results

The simulated approach and continuing speeds were 0.450 and 0.417 m/s at Sutter and 0.431 and 0.385 m/s at Steamboat.

At 200 m the mapped bends suggest a bank rise of 2.65 mm at Sutter and 0.61 mm at Steamboat. The bend radius depends on the length used.

Sutter and Steamboat discharge errors were 52.25 and 53.97 m³/s against 52.24 and 53.99 for DSM2 at 1,323 and 1,327 matched quarter hours.

During 29 false Sutter reversals, the main approach ran upstream 20 times. Median speed fell to 0.041 m/s and kinetic head to 0.086 mm. The junction level was rising 27 times.

## Physics

The full kinetic head is about one centimeter. The change along the main river is much smaller. The outer bank can be higher on a bend.

## Prediction

Both solvers have nearly the same errors and both reproduce the 29 spurious Sutter reversals.

## Decision

Keep the current solver. Test changing pressure and branch draw separately. Nothing was deployed.

## Limitations

The gauge comparison uses slough reach transport. The instantaneous mouth alone has 28 false upstream samples at Sutter. Speeds are modeled section averages.

Use the November 19 2026 noon UTC through December 3 08 UTC historical water records in bay_november_20261227 and bay_fork_water_20261227, their SHA-256 receipts, the same-clock discharge readings in bay_clock_20261227, and the earlier channel-map receipt. Use no later observations for tuning or state updates. Diagnostic replay, no live skill inference. Do not open the protected archive. No observations of pressure at the mouths. Do not deploy.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_fork_pressure_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Keep the current solver. Test changing pressure and branch draw separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/slough-approach-head-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/slough-approach-head-20261228.json)
