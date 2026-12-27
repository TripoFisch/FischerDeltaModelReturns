# Which location was actually used for Puget Sound gauge comparisons?

Registered on December 27 UTC at `e769a47a8c9d7c9760d98f2b88f7ff90ee4ef1dd`. The [temperature
inventory](protocol.md) found that 9446807 is 4.30 km from the
comparison coordinates in `tidal.toml`. It has no qualifying water
temperature. Investigate whether **tide** verification, map locations,
fishing inputs or boundary conditions use the same displaced point.
Audit all four verification stations and two external stages, with
the gauge-forecast advisory separately identified.

## Method and stop rules

Freeze the checked-in region, generated tidal files, shoreline
polygons and agency metadata in [the inventory](inventory.json).
Check NOAA station ID, historical and current service periods,
name, physical coordinates and product type. Determine how the
comparison points were generated and where forecast output, maps
and measured checks read them. Check distances to declared points
and the nearest channel. Use a local metric projection and compare
with the size of the specified search tolerance. Check whether the
direct line crosses any mapped land, with no invented hydraulic
connection. Document boundary references separately. A stage
forcing can be an explicit proxy. A location gap is not by itself
an instruction to move an inlet, junction or instrument onto water.

If the gauge and model are farther apart than the tolerance, or
a gauge name or reference is inconsistent, trace the issue before
any recommendation. Check existing public coverage and record
whether changing a comparison could affect historical published
results. No alteration of published forecasts, weather, model
geometry, map coordinates or raw data in this audit. Require a
separate protocol for a candidate correction, objective system
tests and explicit evidence of the effect before deployment.
