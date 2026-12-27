# Does rainfall actually reach the tidal networks?

Registered 27 December 2026 UTC on d69ad29fce422a1f01d8dda2f08b080d84a97fee.
In the [tidal salinity replay](../network_salt_units_20261227/README.md)
Golden Horn inflow stayed at zero despite a declared 3.2 m³/s
background flow. The tidal reader asks for precipitation and
`base_m3_s`. Some configurations specify `baseflow_m3_s`. The weather
adapter can already store routed discharge instead of rain, and the
runner checks discharge while determining its earliest start. These
are different physical quantities. Determine what each site actually
receives before choosing a remedy.

## Fixed scope and control

Inventory all nine regions. Trace each catchment in a tidal network
through the regional request plan, source identity, quantity, units,
weather-to-flow transform, configured scale, hydraulic inflow and
published node. Include every such junction in Venice, the Bosporus
and Rhine–Meuse. Preserve other inputs and every issued forecast.
Identify source settings that disagree. Do not assume that a named
discharge is observed, belongs to this specific river, or should be
added to an existing meteorological contribution.

Use only the store in a read-only transaction and the public network
files. Capture the current issue once per region, with resolved cycle,
timestamp, node, input notes and file hashes. Read node inflows for
all available forecast frames up to 48 hours after the stated present,
plus the preceding 24 hours. Check actual spacing, counts, non-finite
values, median and range. Do not sample salinity, field observations,
forecast verification series, protected trials or fishing outcomes.

Archive only the driver series needed for this question and a possible
independent replay. For discharge or precipitation use 28 days up to
capture and for marine or tidal boundary levels use 17 days, plus the
next 48 hours of forecast series where available. Include acquisition
times and record qualifiers. Never read non-forecast values after
capture. Report availability separately for observations, derived
runoff and predictions. A mutable store sampled now cannot tell us the
full input vintage used by a previous publication. Keep those sources
separate. Do not score future measurements.

## Decision

Flag a disconnected input only if code tracing shows a quantity or
base-flow mismatch and the issued node is at zero despite a positive
configured dry flow or a positive available route at the same site.
Report missing, stale or nonmatching support separately. Distinguish
routing through the weather adapter from a second runoff calculation,
and an independently gauged river from a scaled proxy. Before making
any change, register a separate paired experiment with hydrology,
water-level, salt, forecast-clock and release checks. No prediction
skill, biological gain or competitor result follows from this audit.
