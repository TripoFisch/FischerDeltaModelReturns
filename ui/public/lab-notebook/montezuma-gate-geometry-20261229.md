# Does the mapped waterway put the two monitors where the solver samples them?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-geometry-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The drawn monitor is close to the right place. The hydraulic gate itself sits roughly 78 metres too far into the marsh on the mapped axis.

## Question

Does the path along Montezuma Slough support the gate and National Steel monitoring positions independently of model error?

## Method

Cross-check the CDEC coordinates with the 2022 aerial view, mapped axes and connected elevation sections. Include the location of the structural gate line and the two rule measurement locations.

## Measured

Report axis lengths, station offsets, alignment along the channel, support for the sensor side, and connected wet area at a consistent reference elevation.

## Results

The 2026 state table identifies MSL with S71. An earlier field evaluation puts S71 downstream. The CDEC coordinate falls 58 m northwest of the photographed gate line, while the axis location of the historical gauge sample falls 67 m northwest. Those side assignments survive a 10 m location shift.

The 512–513 link is farther northwest, about 78 m from the same line. So the modeled sample is 30 m before the hydraulic gate even though its point on a map appears downstream. The station projects just 8 m along the axis from the original mapped distance. The pin itself is 39 m off the centerline.

National Steel lies 24 m along the 9.17 km axis from its assumed observation distance. Its pin is 51 m from the axis near the bank of a bend. At +1 m NAVD88, the terrain gives a connected width of 95 m and area of 415 m² at the projection. The corresponding modeled observation section has 100 m and 409 m² on the same terrain.

## Physics

The physical order of monitor and gate is inconsistent with the hydraulic linkage. A historical field description and the aerial image both favor the downstream side. The precise present intake depth remains unknown.

## Prediction

The geometry test used no error scores.

## Decision

Keep the published model and station mapping intact while comparing both sides in the hydraulic replay. Treat the gate location as a separate issue from the meter’s position.

## Limitations

A 10 m raster cannot resolve the structure or certify sensor depth. Satellite imagery identifies open water and infrastructure but cannot indicate salt, discharge or operation.

## Reproduction

In the prior Bay hybrid environment, set MC and the study path as in the operations guide. Run python -Bu gate_map.py after gate_audit.py with the pinned terrain and axis archives under RESEARCH/input. The pixel positions and source links are in the plan and the geographic receipt.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Compared the geographic position with the hydraulic ordering before deciding whether to move a monitor.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-geometry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-gate-geometry-20261229.json)
