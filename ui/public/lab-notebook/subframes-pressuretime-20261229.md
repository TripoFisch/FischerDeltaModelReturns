# Can higher-order pressure interpolation retain every actual channel discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-pressuretime-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Interpolating the pressure while preserving each original flow gave a much closer average current. An opening threshold still missed by at least 0.0013 m/s.

## Question

Does separating the smooth part of the pressure response from the exact quarter-hour section history finally pass both velocity clocks?

## Method

Preselect the combined continuous, shear-penalized native projection as the spatial response. Keep the original 31 prescribed discharges at every quarter hour and synthetic ambient tide at the same times. Interpolate only the retained pressure transport and its contact rates. Correct every hidden rate using the same spatial response applied to the exact quarter-hour discrepancy. Use identical linear time weights for pressure and rates, with no clipping or pointwise velocity multiplication.

Compare the previous linear blend to a natural cubic spline, a local four-point polynomial interpolant including one-sided edges, and the earlier local M2 and K1 constrained reconstruction. Use only retained-pressure inputs to create the time operator. Compare against both linear baselines and the exact hidden pressure solutions. Include the same domain and regional maxima and 99th percentiles as before, section budgets with real endpoint rounding, continuity, integrated response, rate signs, maximum interpolation weights and forcing corrections. Also compare each higher-order pressure-only estimate before applying the mandatory conservative correction.

These are offline reconstructions from both sides of the gap. The older hourly peak near channel 464 is known, so these are development tests. Do not use any extra weather series, observations or pressure solutions.

## Measured

Retain the previous current thresholds against both linear references at both clocks, flux, bank and local residual tests, pressure contact release checks and the earlier affine bounds. Compare the linear blend identically before accepting any result. Record pressure-only controls separately. Require every nonnegative eligibility check for the same method at both spacings. Do not promote without independent time and grid transfer.

## Results

The linear control reproduced the earlier paired result. With original hourly inputs, a natural cubic gave 0.00081 m/s RMS and a 0.09726 m/s maximum. Correcting the missing flow removed all 11,351 release-level misses in 11,532 pressure-only section checks.

The local polynomial and constrained tide alternatives gave maxima of 0.09731 and 0.09558 m/s. All three higher-order variants passed the domain peak guard but missed the near-contact allowance of 0.09426 m/s. Their largest discrepancy was again at row 343 in triangle 12294.

All four time methods passed the four-hour test. Against the pressure-only control, the corrected spline reduced four-hour RMS from 0.03082 to 0.01463 m/s but raised its maximum from 0.427 to 0.677 m/s.

## Physics

The section history is essential to this comparison. A cubic approximation of pressure uses different information from a cubic approximation of the section flows alone.

## Prediction

Both retained endpoints and synthetic forcing are available. This is an interpolation of known model fields.

## Decision

Reject these fixed-endpoint profiles as a general velocity solution. Keep the criteria and check tangential freedom along the shoreline.

## Limitations

Keeping the original flow series and six analytical constituent fields is essential. Screening against the same solver is a numerical test only. A point at a particular fraction of the opening may still oppose the target mean.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject these fixed-endpoint profiles as a general velocity solution. Keep the criteria and check tangential freedom along the shoreline.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-pressuretime-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-pressuretime-20261229.json)
