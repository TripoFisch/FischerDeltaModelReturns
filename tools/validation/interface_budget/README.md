# Bay/coast signed flux and seam-inventory audit

This is a read-only diagnostic on two fixed reused historical windows, not an
issued forecast contest. The plan is frozen before new field scores. Existing
production fields and source caches are copied with hashes; original services,
observations and publication directories are not changed.

The first experiment separates current correction and constituent blending on
the Bay/coast join, with whole-mesh water and scalar-volume proxies. Local face
concentration times discharge is a diagnostic of the represented fields, not a
new ambient transport solver. Positive flux points out of each domain. Gross
outward and inward fluxes are retained before edge summation. Salinity volume
is not salt mass; temperature volume is not heat energy. The coastal mesh
represents at most its configured upper 100 m, so its inventory is not the
whole ocean column.

Raw remapped and corrected surface-current fields are checked on exactly the
same radar time/cell support. Native top-level and carried-depth means are kept
as separate representation diagnostics. WCOFS assimilates radar, so this
historical check is not an independent source-model holdout. Original profile
and correction-stage availability is explicitly gated; missing stages cannot
be replaced with invented historical observations.

Run `python -m pytest python/tests/test_interface_budget.py -q` for analytic
wet-volume, scalar-product, sign-reversal, missing-support and direction tests.
The initial analytical test's hand-calculated expected scalar integral was
corrected to 37/24 before field evaluation; the integration implementation was
unchanged.
