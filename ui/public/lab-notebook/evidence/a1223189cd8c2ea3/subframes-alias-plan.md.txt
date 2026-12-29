# What do the sparse tidal snapshots miss between frames?

Is agreeing with a linear target enough when an earlier 15-minute forcing series still exists?

## Design

On every grid retain the earlier 31 contacts and their original archived 15-minute discharge values. Decimate to 30, 60, 120 and 240 minutes and compare every omitted quarter-hour to interpolation from the coarser samples. The last usable row is 593, giving the same span per grid and exact spacing. Keep the six experimental openings distinct from the earlier 25.

Compare linear discharge, monotone piecewise cubic, ordinary cubic spline and a local trend plus the principal lunar semidiurnal and solar-lunisolar diurnal frequencies. For the last option use the nearest eight bracketing time records, least-squares fits and an endpoint linear residual so the interval boundaries are exact. Any unsolved interval stays explicit. No unretained discharge may inform these estimates.

Compare signed and absolute integrated water-volume errors, direction, pointwise absolute and RMS differences, strict and release budget checks, and the timing and count of linearly interpolated reversals on the recovered quarter-hour series. These are full reconstruction controls, not forecasts from sparse history.

## Evidence and decision

Require zero release budget misses and unchanged reversal counts before discarding any original time samples. Treat identical signs and lower RMS error as partial evidence only. Report multiple spacings on each grid to separate timing from geometry.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

This checks interpolation against archived model forcing. Measurements would be needed to establish which better represents actual water.
