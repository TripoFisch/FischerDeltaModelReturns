# Does the Dutch detail model match measurements after the barrier was built?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/dutch-completion-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Six field comparisons support a bulk barrier coefficient near one. The reported direction-specific laboratory coefficients do no better than a single unit coefficient.

## Question

How closely do physically measured discharge coefficients at the last construction stage transfer to the real barrier, and how do the values compare with the existing gate assumptions?

## Method

Use Delft Hydraulics Z88 (1989) Tables 8.4 and 8.5 and the uncertainty discussion on printed pages 8.26 to 8.28. Enter only six paired effective coefficients from the completed channels with the side fill. Keep Roompot, Schaar and Hammen separate, with ebb and flood distinguished. Compare to the reported field ranges and their midpoints. Keep preceding stages out of the completed-works test.

Compare an unadjusted unit coefficient, the code's normal open coefficient, a uniform average of the six detail-model coefficients and the physical coefficients for each gap and direction. State whether a comparison uses the same reference area and gauge locations. Distinguish the 1:40 section flume, distorted M1000 tide basin and undistorted M1001 gap model. The field values are visible in the report and are not a blind test.

## Measured

Report the signed, absolute and squared-root mean square discrepancies in coefficient units, interval distances and tolerance counts. Include both fractional uncertainty scales 10 and 15 percent as sensitivity, with no assumption of independent normal errors. Do not infer a channel-specific setting if the support or uncertainty is inadequate.

## Results

At Hammen, Schaar and Roompot in 1986, the average absolute coefficient difference from field midpoints was 0.0267 for the laboratory. The unit and laboratory-average alternatives both gave 0.0250.

All six laboratory points fell within ten percent of the field midpoints. Only two were within the narrower printed ranges themselves. A literal 0.82 missed all six at 15 percent tolerance.

The work-harbour levels include losses outside the sill. The detailed study cannot select the corresponding device multiplier in a coarse one-dimensional model.

## Physics

These are comparisons against two-hour windows around peak ebb and flood for completed sections with side fill. The observed spread and reported uncertainty limit fine distinctions.

## Prediction

This physical benchmark does not evaluate a forecast. Modern tide replays were assessed separately.

## Decision

Keep the coefficient near one as a laboratory hypothesis. Do not change the live multiplier on this evidence.

## Limitations

Work-harbor head differences include the approach channels. A coefficient inferred at those gauges need not equal a local sill coefficient or a device multiplier.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the coefficient near one as a laboratory hypothesis. Do not change the live multiplier on this evidence.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/dutch-completion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/dutch-completion-20261229.json)
