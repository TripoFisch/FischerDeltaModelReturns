# What do the sparse tidal snapshots miss between frames?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-alias-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Linear hourly snapshots put a tidal reversal a median 194 seconds away from its quarter-hour reference at six experimental channel ends.

## Question

Is agreeing with a linear target enough when an earlier 15-minute forcing series still exists?

## Method

On every grid retain the earlier 31 contacts and their original archived 15-minute discharge values. Decimate to 30, 60, 120 and 240 minutes and compare every omitted quarter-hour to interpolation from the coarser samples. The last usable row is 593, giving the same span per grid and exact spacing. Keep the six experimental openings distinct from the earlier 25.

Compare linear discharge, monotone piecewise cubic, ordinary cubic spline and a local trend plus the principal lunar semidiurnal and solar-lunisolar diurnal frequencies. For the last option use the nearest eight bracketing time records, least-squares fits and an endpoint linear residual so the interval boundaries are exact. Any unsolved interval stays explicit. No unretained discharge may inform these estimates.

Compare signed and absolute integrated water-volume errors, direction, pointwise absolute and RMS differences, strict and release budget checks, and the timing and count of linearly interpolated reversals on the recovered quarter-hour series. These are full reconstruction controls, not forecasts from sparse history.

## Measured

Require zero release budget misses and unchanged reversal counts before discarding any original time samples. Treat identical signs and lower RMS error as partial evidence only. Report multiple spacings on each grid to separate timing from geometry.

## Results

Of 2,232 hidden hourly comparisons at those openings, 30 had the wrong sign. Linear discharge differed by 10.56 m³/s RMS. Across the 120 matched reversals the largest timing difference was 991 seconds.

An ordinary cubic reduced this to 6.11 m³/s but introduced two extra reversals. A shape-preserving cubic gave 6.43 m³/s with 22 sign mistakes. Fitting the tide locally gave 7.98 m³/s with four extra reversals.

No interpolation passed the release budget even at half-hour spacing. The 25 older contacts are retained separately. All three mesh cases use the same history. Some earlier contact locations vary by mesh.

## Physics

Nearby model times contain direction changes and flow amplitudes that two endpoint values cannot resolve.

## Prediction

The comparison uses hidden values of a previously computed forcing series. These are not independent measurements.

## Decision

Keep the original 15-minute discharge inputs at all 31 contacts in further work. Reject coarser substitution.

## Limitations

This checks interpolation against archived model forcing. Measurements would be needed to establish which better represents actual water.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the original 15-minute discharge inputs at all 31 contacts in further work. Reject coarser substitution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-alias-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-alias-20261229.json)
