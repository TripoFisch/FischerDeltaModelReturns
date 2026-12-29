# How well does a constant-coefficient Sturgeon culvert reproduce a 2005 gate survey?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-pipe-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A full pipe with the test coefficient 0.65 passed too much water at A3W.

## Question

Does a simple partially filled round culvert explain the field response at an ungauged flap angle?

## Method

Use only the 10 May 2005 upstream acoustic Doppler measurements and hydraulic heads for Alviso pond A3W reported by the USGS. These are discharge conditional on observed head, not issued forecasts. The survey describes a 48 inch horizontal pipe, a flap gate, nearly full inflow and a loss change near 0.63 ft. The original control unit is one pipe. Do not compare three operating gates with a one-gate figure. The number of gates, calibration sensor, units, measurement scatter, failed readings and data gaps all stay explicit. No data after the documented equipment break can be assigned to the earlier clock without a time label.

Use Sturgeon’s circular pipe area and head cap at the upstream depth. Treat a full pipe and coefficient 0.65 as the fixed reference, a conventional structure benchmark used in regional pool tests. This is a diagnostic coefficient, not a claim about the gate. First alternative lowers the inflow by three inches from the four-foot crown. Also show near-full bounds of one and six inches of air gap. Second alternative uses the full section and a positive constant discharge coefficient fit only on eligible training head groups. Derive the fitted constant by least squares in discharge. Compare against the USGS fitted curve on the same supported heads. No ad hoc measurement offsets.

Report absolute and signed flow error, RMSE and median absolute error, support, influence of single points and sensitivity to one marker radius of x and y. Use unweighted recovered point pairs with no duplication of hidden symbols. Separate head bands below and above 0.63 ft. Report all identifiable observations. Include errors against PONDCALC only as an in-sample calibration comparison. If the plot cannot separate paired observations, report the missing sample and retain only supportable comparisons. No extrapolation past the graph as a field prediction.

## Measured

Require exact reference discharge and no reverse flow under the configured one-way setting. Check code agreement with the compiled Sturgeon pipe law when supported, otherwise verify the formula and dimensions independently. Require at least 5% lower RMSE in both the full and higher-head sets and no increase at low heads to support an alternative. Any fitted constant requires disjoint training and evaluation head groups. Treat the score as diagnostic if observations cannot establish a robust sign.

## Results

The compiled pipe reference had 20.27 ft³/s RMS error and 15.88 ft³/s positive bias per pipe. Leaving one, three or six inches unfilled reduced RMS error to 19.94, 18.62 and 15.87 ft³/s.

Three- and six-inch sensitivities passed the relative gain threshold. The one-inch case did not. A trained coefficient with the full area did better still at 13.17 ft³/s.

## Physics

An unfilled area can reduce discharge. The assumed gaps are controlled perturbations and the 2005 plot cannot establish each gate’s actual waterline.

## Prediction

Conditional replay on one historical survey. No current pond or tide forecast was validated.

## Decision

Keep cross-section sensitivity in the test suite. Do not change gate geometry to a chosen gap.

## Limitations

This is a measurement-conditional structure test. The survey was used to calibrate PONDCALC and informs these choices. It cannot be an independent field validation or determine how many gates are open today.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep cross-section sensitivity in the test suite. Do not change gate geometry to a chosen gap.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-pipe-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-pipe-20261229.json)
