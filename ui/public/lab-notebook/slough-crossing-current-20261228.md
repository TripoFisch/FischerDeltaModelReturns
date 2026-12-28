# Does the passing river lower the water at a slough with no draw?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/slough-crossing-current-20261228.html) · River budgets and transport · 2026-12-28 · completed

At typical flow the passing river raised the water in both sloughs when they took no net flow.

## Question

Does the computed near-bank pressure response require flow into the slough? Does it survive a rising tide?

## Method

After the prescribed-discharge experiment compare to zero net branch draw at the far section while preserving arrival on the main river. Keep the same four approach states. Evaluate 6 and 8 m and a 4 m mesh for the full and blocked cases. Also drive a changing tide around the original negative-flow snapshot at each fork using original five-minute model flows on the same fixed beds with and without advective momentum. Include 3 h before and 1 h after the selected state. Compare centre to the entrance 85 m and 160 m along the branch, and pressure patterns across the river at the mouth. Check rising-tide times with signed branch observations afterwards, never choose forcing based on those observations.

## Measured

Require coherent sign across meshes and a closed water budget before interpreting a local effect. A blocked slough diagnoses tendency only. Changing imposed discharge is not a prediction. No promotion without coupled and independent discharge skill.

## Results

With no draw the 85 m water level exceeded the junction center by 3.31 to 3.54 mm at Sutter and 4.32 to 5.00 mm at Steamboat on 4, 6 and 8 m meshes.

With historical flow the corresponding drops were 3.87 to 4.06 mm and 0.25 to 0.78 mm.

During the changing tide Sutter had ten imposed upstream samples among 16 matched rising-water readings. No gauge reading was upstream. At Steamboat the model had 13 and the gauge 10 of 17.

## Physics

The local pressure difference changes sign when the historical slough draw is restored. Speed alone cannot set a constant suction term.

## Prediction

The moving tide describes a pressure response to the imposed discharge. The 2D patch did not predict that discharge.

## Decision

Do not add a fixed suction adjustment. Test a coupled split driven by levels and the approach current. Nothing was deployed.

## Limitations

Zero flow is imposed at the distant end. Local circulation is possible. Only the discharges vary in the moving test. A timestamp serialization failure required repeating those runs.

Use the November 19 2026 noon UTC through December 3 08 UTC historical water records in bay_november_20261227 and bay_fork_water_20261227, their SHA-256 receipts, the same-clock discharge readings in bay_clock_20261227, and the earlier channel-map receipt. Use no later observations for tuning or state updates. Diagnostic replay, no live skill inference. Do not open the protected archive. No observations of pressure at the mouths. Do not deploy.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_fork_pressure_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Do not add a fixed suction adjustment. Test a coupled split driven by levels and the approach current.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/slough-crossing-current-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/slough-crossing-current-20261228.json)
