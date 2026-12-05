# Exact coastal interval budgets

The existing coastal correction increases the area-weighted continuity-residual
RMS near the join from **0.000352590 to 0.002934408 m/s (8.32 times)**. This is
a consistency check of the represented carrier and level fields, not a measured
ocean-volume loss or a predicted water-level drift.

| Fixed mask | Cells | Remapped source RMS (m/s) | Existing control RMS (m/s) |
| --- | ---: | ---: | ---: |
| Incident to the join | 43 | 0.000352590 | 0.002934408 |
| All vertices below the 100 m cap | 418 | 0.000237440 | 0.000613786 |
| At least one vertex at the cap | 1,825 | 0.000597084 | 0.000597080 |
| Whole coastal carrier | 2,243 | 0.000553288 | 0.000599917 |

All 336 consecutive hourly intervals from the frozen November 21–December 5
reconstruction are included. The two branches use identical published geometry
and levels. The masks use topology and reference depth, not measured error.
Join cells overlap the uncapped shelf mask; they are not additional independent
samples. This replay is not an as-issued forecast.

For each triangle, the ledger computes

`residual = V(end) - V(start) + integral(outward H*u flux, dt)`.

Two-point spatial Gauss quadrature integrates the edge product exactly.
Simpson endpoint/midpoint quadrature integrates its quadratic time dependence
exactly under the native linear field interpolation. Thus no selected
finite-difference stencil approximates the storage tendency. A separate
Cartesian product-rule calculation agrees within 6.58e-7 m3 per triangle-hour;
internal-edge cancellation closes the global ledger within 4.30e-6 m3 per
hour. A separate auditor using local Cartesian fits and analytic time
coefficients, without importing this ledger, checks all 1,507,296 cell-interval
records: maximum residual difference 2.35e-17 m/s, maximum cell-volume difference
6.34e-7 m3 and maximum boundary-aggregate difference 1.15e-5 m3. It also verifies
the masks and identical raw/control levels. These are numerical identities,
not evidence of physical continuity.

The correction substantially reduces the signed cumulative Bay/coast mismatch,
from 4.605e9 to 6.570e7 m3, while the sum of absolute hourly edge mismatches
remains 3.978e11 m3. Here the absolute value is taken after integrating each
edge's signed transfer over an hour; these sums are not continuous gross fluxes
and can conceal reversals within an hour. Opposite signs and repeated tidal
exchange explain why they must not be conflated with signed totals. The
land-boundary sum of absolute hourly edge transfers is also nonzero in both
branches (approximately 1.08e11 m3 over the window). These are inconsistencies of the projected carrier
field; shoreline reflection of particles does not prove its water flux closes.

The offshore carrier caps depth at 100 m. Without the unresolved vertical
exchange across that cap, the whole-domain diagnostic is not a complete ocean
water budget. The join cells are shallower, so that limitation cannot explain
the join's correction-induced increase. No missing source, bathymetric change
or real ocean loss is inferred from these residuals.

**Decision:** keep this as a diagnostic, not a new correction. A divergence-free
increment leaves every existing cell residual unchanged. Test replacement of
the old current correction as a separate declared experiment; do not claim
that stacking a conservative increment repairs the complete water budget.

The first two attempts stopped on output-directory and frozen-input permissions
before calculating fields. Their logs are retained. The successful third
attempt used the same source and plan, read the root-owned frozen inputs without
changing their permissions, and completed in 3.34 seconds within one CPU and
3 GiB. No model or production behavior changed.
