# Could the flap opening change enough with head to explain the missing flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-hinge-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The combined opening and high-head resistance improved the A3W fit but reached the permitted amplitude limit.

## Question

Can a passive hinge explain the observed head–discharge response more reliably than fitting a fixed orifice?

## Method

Use only the 10 May 2005 upstream acoustic Doppler measurements and hydraulic heads for Alviso pond A3W reported by the USGS. These are discharge conditional on observed head, not issued forecasts. The survey describes a 48 inch horizontal pipe, a flap gate, nearly full inflow and a loss change near 0.63 ft. The original control unit is one pipe. Do not compare three operating gates with a one-gate figure. The number of gates, calibration sensor, units, measurement scatter, failed readings and data gaps all stay explicit. No data after the documented equipment break can be assigned to the earlier clock without a time label.

Test two shape changes on the full area. Hinge opening follows the sine of the static angle whose tangent is head divided by a positive effective gate loading expressed as water depth. An independent saturating alternative treats a discharge-dependent downstream drag as a coefficient proportional to one over the square root of one plus head divided by a positive depth scale. Test their product as a high-risk three-parameter response. Use the DSM-style square-root law multiplied by these dimensionless openings, with positive flow coefficient at most one. Include a simple full-pipe constant fit. Use positive scales from 0.01 to 10 ft in 121 logarithmic steps with the amplitude fitted analytically at each point. Keep every proposal fixed for the comparison.

Before scoring, partition the plot by successive 0.25 ft head intervals anchored at zero. Leave out each whole occupied interval and fit on the rest, never on the same measurement twice in one fit. A model needs at least four independent occupied training intervals and ten training points per fold. Repeat with 0.5 ft blocks and with 0.25 ft blocks shifted by 0.125 ft where supported. Report interval coverage explicitly. These are tests across different measured heads, not time-separated issue runs.

Report absolute and signed flow error, RMSE and median absolute error, support, influence of single points and sensitivity to one marker radius of x and y. Use unweighted recovered point pairs with no duplication of hidden symbols. Separate head bands below and above 0.63 ft. Report all identifiable observations. Include errors against PONDCALC only as an in-sample calibration comparison. If the plot cannot separate paired observations, report the missing sample and retain only supportable comparisons. No extrapolation past the graph as a field prediction.

## Measured

At least 5% lower group-held-out RMSE than a calibrated constant on the whole response and both head regimes, with no deterioration on supported shifted or wider groupings. Require the direction of improvement to survive omitted single points and marker-scale perturbations. Treat a parameter on a search bound as unresolved. No promotion from a single hardware test.

## Results

Blocked head ranges produced RMS errors of 13.17 ft³/s for the tuned constant, 14.36 for hinge motion alone and 12.23 for resistance alone.

The product of both effects reduced the error to 7.00 ft³/s. Its amplitude reached one. Each case used the same per-pipe observations.

## Physics

Pressure-dependent opening and additional dissipation at high head resemble the data. Hitting an amplitude limit weakens physical identification.

## Prediction

The improvement repeats across head partitions within a historical site. Independent gate transfer remains unresolved.

## Decision

Test a sum of losses without a free amplitude. Keep this fit as a local comparison only.

## Limitations

This is a measurement-conditional structure test. The survey was used to calibrate PONDCALC and informs these choices. It cannot be an independent field validation or determine how many gates are open today.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test a sum of losses without a free amplitude. Keep this fit as a local comparison only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-hinge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-hinge-20261229.json)
