# Does the Calcasieu laboratory loss ratio use the measured barrel velocity?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/calcasieu-gauge-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

One published loss coefficient remained inconsistent with the direct head and discharge readings after the measurement stress test.

## Question

How reproducible is the published energy accounting across the head, gate angle and dimensionless representations of the same 24 tests?

## Method

Use the native vector paths on report pages 7–9 and 13–14. Figures 3–4 give total head loss measured across the single barrel, not gate-only losses. Figure 6 checks maximum submergence without inserts. Figure 5 gives the angle, and figures 11–12 reuse the angle with loss and weight groups. Match by insert count, opening class and order along each line, checking angle and flow independently. Keep the two head settings separate. The first four charts and their shapes are visible. Some low-head points appear at odds with a direct loss-ratio reconstruction. This is an exploratory measurement audit.

Use axis rectangles and line vertices as primary coordinates. Check against the actual path envelopes of the markers and redundant plots. Require agreement within one symbol radius. At both minimum and maximum settings estimate K directly as total loss divided by (Q/100)²/(2g), with Q in prototype ft³/s, then compare to figure 11 including a ±0.004 ft bound for two point gauge readings and an independent ±one-symbol measurement bound. Inspect the no-insert case first. Do not discard low-flow or inconsistent points.

Use the effective diameter with πD²/4 equal to 100 ft² in the figure 12 weight ratio. Recover the corresponding equal-arm loading head W/(γA), using the published discharge. A loading rate inferred from this chart is diagnostic only, since it uses measured flow. Compare across head settings and compare with the independent fully submerged opening heads on report page 6. Keep the weight based sensitivity in the transfer experiment separate from the measured opening-head sensitivity.

## Measured

Require four measured discharge and head pairs in each of the six classes, unique series attribution and an independent representation within one marker radius per point to use the source. If a derived figure is incompatible even at gauge plus marker uncertainty, label that transformation unsupported, retain the direct whole-system readings and do not repair the published data. No discharge validation unless the compared boundary conditions match.

## Results

All 24 direct head and discharge pairs have their own visible vector markers. The repeated direct measurements with no inserts at higher water agree to within 0.181 ft³/s and 0.00011 ft.

At the lowest flow in that series, the direct and plotted loss ratios differ by about 1.60. That exceeds the 0.004 ft point-gage allowance plus the marker-size sensitivity.

The first audit also stopped at an angle discrepancy in a different insert series. The separate angle check kept that failure visible.

## Physics

The measured total head can be smaller than one barrel velocity head. Direct discharge can support system-loss comparisons without validating a gate-only transformation.

## Prediction

No new prediction tested. Conflicting measurements cannot justify changing a solver.

## Decision

Retain direct observations and flag the derived discrepancy. Do not infer an isolated gate loss.

## Limitations

The piezometer differences apply to the entire system, which includes friction, entrance, exit and a moving gate. Inferred loss or loading for the gate itself cannot independently calibrate gate discharge.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain direct observations and flag the derived discrepancy. Do not infer an isolated gate loss.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/calcasieu-gauge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/calcasieu-gauge-20261229.json)
