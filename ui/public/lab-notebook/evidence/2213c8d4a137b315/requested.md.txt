# Which regional water-temperature requests can actually deliver a measurement?

Registered December 27 UTC on `54dbb2bdb3759c959bc4f57ace7514b3f1c16b03`.
The [Green River check](protocol.md) found a temperature request
for a USGS site with no matching instrument. Determine how widespread
this is. All nine regions are in scope, excluding synthetic test
regions. The [original field inventory](../field_outlook_20261227/README.md)
already showed which reaches carry temperatures in one forecast.
The new question is which inputs have real instrument support.

## Coverage and decisions

Enumerate every explicit water temperature request in each
`region.toml` and separately identify releases, matching stations
and other quantity names. Trace the active adapter source and
temperature field requirements. Use the declared NOAA or USGS
identifier and exact measurement for that station. Check the latest
agency metadata for each requested USGS 00010 instantaneous thermometer
or NOAA water temperature instrument, including measurement dates,
possible changes, frequency, location and unresolved multiplicity.
When a thermometer exists check for readings on December 1–25, 2026
in UTC, with agency flags and valid units as in [the first screen](protocol.md).
Require at least 80% exact hours to show reliable measurement support
for this window. Report available readings below that cutoff as
partial. Preserve other services separately and identify where
instrument access or semantics cannot be confirmed. Explicit
requests and automatically obtained model temperatures are different.
No claims that absence of a request means a lack of suitable
external sources. Do not access any protected holdout or late
December targets, private forecasts or credentials.

Compare the request inventory with the published field availability
already checked, by reach. Do not infer that a request produces a
forecast, or that a field is accurate because a thermometer exists.
Stop on mismatched identities. Do not assign water temperatures
from a different channel or time. Report any missing operational
dependency before proposing an adapter or a configuration change.
No deployment, model scoring or change to protected species rules.
