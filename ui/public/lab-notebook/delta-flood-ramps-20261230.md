# Can a sloping bank replace the abrupt jump in channel width?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-ramps-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A sloping bank reduced the large width mistakes. Interpolating earlier measured sections produced smaller average errors across all three quantities, with a major area regression in 2011.

## Question

When the floodway first begins to carry water, does a family of connected elevations predict held measured area and speed better than a single step?

## Method

Integrate depth and Manning conveyance across a uniform spread of bench elevations. Predict withheld winter widths, section areas and velocities at measured discharge.

## Measured

Retain per-visit absolute and log errors, mass closure, support exclusions, and baseline results from the previous section test.

## Results

The median-width slope reduced width error from 514 m to 306 m compared with the area-based step. Section area error rose from 755 to 955 m² and speed error rose from 0.341 to 0.481 m/s.

The same slope gave widths of 1,086 m and 1,334 m where the observed intermediate sections were 975 m and 1,640 m. The discharge-threshold alternative missed both at only 55 m, despite reducing average speed error to 0.313 m/s.

Piecewise interpolation between measured discharges achieved mean errors of 296 m in width, 655 m² in area and 0.275 m/s in velocity. Its 2011 area error was 1,077 m² against 556 m² for the area-based step. Two of ten visits required extrapolation.

After removing the two inconsistent records, empirical interpolation missed area by 611 m² versus 402 m² for the step and 313 m² for the discharge-based ramp. The result depends on sparse high-flow measurements.

## Physics

A continuum of elevations helps at some intermediate widths. An unconstrained measured curve can fit aggregate geometry without resolving how the water crossed the bank.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Retain the three methods as controls. No method met the cross-winter requirements for all three quantities, so no production setting changed.

## Limitations

Observed discharge is a required input. This comparison tests the section transformation and does not predict incoming flow. A single conditional relationship cannot represent all hysteresis or shifts in survey position.

The 1998 and 2011 winters supplied three visits each. The fitted channel shape is weakly constrained near bank engagement and outside the measured range.

## Reproduction

Follow README.md in tools/validation/delta_flood_boundary_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered after observing abrupt width transitions in the earlier section trial, before evaluating graded banks or flow-threshold alternatives.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,080 position, 216 flow and 36 bank checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-ramps-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-ramps-20261230.json)
