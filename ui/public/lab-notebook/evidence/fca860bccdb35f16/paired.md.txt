# Can we route the six existing weather-fed rivers into the tidal solver?

Registered 27 December 2026 UTC on d69ad29fce422a1f01d8dda2f08b080d84a97fee.
[One public issue](inventory.json) showed 192 consecutive zero inflows
after issue in the Golden Horn and at all five Venice catchments. These
same sites already have weather-derived discharge. The two Rhine–Meuse
proxies need a separate experiment. Do not change them in this one.

## Fixed comparison

Compare the existing precipitation lookup against the existing routed
ISPRA-adapter discharge at exactly the six named junctions in the
[inventory](inventory.json). Enable its own forecast through the
standard discharge path. Preserve the corrected Bosporus salt units,
all inlet concentrations, levels, gates, mixing, drivers, solver steps,
geometry and model parameters. The weather adapter already computes
the catchment response. Do not compute it twice, add a second baseflow
or add a second handoff. Keep the existing routing parameters from
region.toml, including 3.0 m³/s on the Cuori route where the disconnected
tidal table said 5.5. Report the disagreement.

Use the immutable private snapshot captured 27 December 10:08:26 UTC,
SHA-256 4244441b84e310eae62fbd91882243b2ee7da9ce4946092d28af5de8119c4262.
Simulate 16 December 00 UTC through 29 December 09 UTC. Warm up for
seven days. Compare all quarter hours from 23 December 00:15 through
27 December 09:00 as historical forcing. Then check the 192 quarter
hours through 29 December 09 UTC with only the forecasts in the
snapshot after the join. Remove all non-forecast samples after the
join in the two simulations. The 09 UTC join is a common forcing
boundary. The snapshot was collected later. This is an engineering
replay and a forward sensitivity calculation, never a reissue or
a forecast skill score. Check for pre-join gaps and qualifiers.
Use the existing gap rules. Do not substitute new cycles or relax
rules if data are inadequate. Never read future outcomes.

## Checks before a recommendation

Require all six controls to receive zero on the original path, and
each treatment to receive its own route once through both periods.
Before sampling, recompute the interpolated, theta-weighted inflows
independently to within 1e-7 m³/s per step. Require positive finite
flow throughout, no violations of the configured cap and no missing
times. Check daily node file readback against the actual encoding
limits. Compare volumes, daily variation, levels and salinity. Require
finite depths and flows, no negative depth, salinities within 0.001
of physical bounds from zero to the highest salt source and unchanged
stage drivers. Report any changes in barrier operations. Stop automatic
promotion for a changed gate regime, nonconvergence, a different input
point, or a level change over 0.05 m anywhere at the named comparison
stations. Preserve old fields and all rollback data.

Use available independent interior Venice gauge readings only if
provenance and datum match and access is permitted on this window.
Require at least 80% of the expected timestamps at an eligible site
and paired samples. Report matching count, RMSE and signed bias for
both runs. Hold promotion for an RMSE increase over 0.005 m at any
eligible gauge. External sea levels used as inputs cannot be counted
as verification. If gauges are absent, report that gap and restrict
any decision to a water-input repair. Document forecast reach, missing
forcing, bad results and uncertainty. Score no competitors, held
reading, biology or fish catch in this wiring check. Require tests and
production guards separately.
