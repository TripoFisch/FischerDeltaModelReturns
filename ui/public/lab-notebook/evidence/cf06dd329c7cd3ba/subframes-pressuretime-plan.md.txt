# Can higher-order pressure interpolation retain every actual channel discharge?

Does separating the smooth part of the pressure response from the exact quarter-hour section history finally pass both velocity clocks?

## Design

Preselect the combined continuous, shear-penalized native projection as the spatial response. Keep the original 31 prescribed discharges at every quarter hour and synthetic ambient tide at the same times. Interpolate only the retained pressure transport and its contact rates. Correct every hidden rate using the same spatial response applied to the exact quarter-hour discrepancy. Use identical linear time weights for pressure and rates, with no clipping or pointwise velocity multiplication.

Compare the previous linear blend to a natural cubic spline, a local four-point polynomial interpolant including one-sided edges, and the earlier local M2 and K1 constrained reconstruction. Use only retained-pressure inputs to create the time operator. Compare against both linear baselines and the exact hidden pressure solutions. Include the same domain and regional maxima and 99th percentiles as before, section budgets with real endpoint rounding, continuity, integrated response, rate signs, maximum interpolation weights and forcing corrections. Also compare each higher-order pressure-only estimate before applying the mandatory conservative correction.

These are offline reconstructions from both sides of the gap. The older hourly peak near channel 464 is known, so these are development tests. Do not use any extra weather series, observations or pressure solutions.

## Evidence and decision

Retain the previous current thresholds against both linear references at both clocks, flux, bank and local residual tests, pressure contact release checks and the earlier affine bounds. Compare the linear blend identically before accepting any result. Record pressure-only controls separately. Require every nonnegative eligibility check for the same method at both spacings. Do not promote without independent time and grid transfer.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

Keeping the original flow series and six analytical constituent fields is essential. Screening against the same solver is a numerical test only. A point at a particular fraction of the opening may still oppose the target mean.
