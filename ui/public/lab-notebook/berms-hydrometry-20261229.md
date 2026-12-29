# How much of the old flap-gate discharge curve can we recover?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-hydrometry-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The A3W plot supports 27 paired discharge readings at surveyed water-level differences.

## Question

Can the observed gate response be separated from the fitted curve well enough for a conditional discharge comparison?

## Method

Use only the 10 May 2005 upstream acoustic Doppler measurements and hydraulic heads for Alviso pond A3W reported by the USGS. These are discharge conditional on observed head, not issued forecasts. The survey describes a 48 inch horizontal pipe, a flap gate, nearly full inflow and a loss change near 0.63 ft. The original control unit is one pipe. Do not compare three operating gates with a one-gate figure. The number of gates, calibration sensor, units, measurement scatter, failed readings and data gaps all stay explicit. No data after the documented equipment break can be assigned to the earlier clock without a time label.

Read the source directly. Prefer numeric observations or original vector marker centroids. Otherwise use two render scales, keep the source frame and axis labels explicit, and flag touching marks. Identify plot bounds from axis ticks. Record a calibration residual in both units, symbol radius and all ambiguity. Compute a separate check against the same report’s fitted equation or digitized fitted line. Include submerged and partially full caveats. Require visible corroboration of style and placement. Preserve historical operating context and the source dates.

## Measured

Require units, axes, per-pipe interpretation, scale linearity and measured symbols to be independently readable. Require at least six unambiguous points and three distinct head levels to score the full response. Each subrange needs three measured points to support separate errors. Exclude ambiguous and clipped markers from primary scores and retain exclusion details. Reject an unknown measurement basis.

## Results

The recovered diamonds represent one pipe after division of total discharge by three. There are 26 distinct heads, with 9 readings below 0.63 ft and 18 at greater heads.

The reproduced agency prediction at the diamond positions differed from its own plotted squares by at most 0.033 ft³/s. This checks the plotted coordinates only.

The measurement gap and original clock remain explicit. The plot does not identify time for each event.

## Physics

Measure pond head relative to the trash rack. The nearby open slough can have a different stage. The figure does not supply dispersion around the measured total or the share of each individual gate.

## Prediction

A marker stress test cannot determine the uncertainty in a real field velocity survey.

## Decision

Keep the recovered pairs for conditional testing of one pipe. Do not infer a continuous record or a new stage rating.

## Limitations

This is a measurement-conditional structure test. The survey was used to calibrate PONDCALC and informs these choices. It cannot be an independent field validation or determine how many gates are open today.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the recovered pairs for conditional testing of one pipe. Do not infer a continuous record or a new stage rating.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-hydrometry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-hydrometry-20261229.json)
