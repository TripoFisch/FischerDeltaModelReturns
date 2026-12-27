# Where can we test Puget Sound temperatures against the water and another forecast?

Registered on December 27 UTC at `e769a47a8c9d7c9760d98f2b88f7ff90ee4ef1dd`.
The [published inventory](../field_outlook_20261227/README.md)
found no tidal temperature field. Puget Sound has a [protected Chinook
screen](../../../regions/puget-sound/fishing.toml), with no targeted
fishing prediction. A missing report cannot establish absence of fish.
The NOAA station files previously used on the Columbia cover the wider
region. No Puget Sound forecast errors will be calculated here.

## Observations

Check **all six** NOAA sites listed for stages and scoring in
[the tidal network](../../../regions/puget-sound/tidal.toml).
Keep the two outer references 9444900 and 9449880 separate from
the four comparison stations 9447130, 9446484, 9445958 and 9446807.
Use the actual station metadata, including any disagreement with a
network label. These codes identify tide gauges. Do not assume water
temperature, depth, circulation, species or fishery conditions from
a water level reading.

Request hourly CO-OPS water temperature in °C for August in each of
2023, 2024, 2025 and 2026 and December 1 through 25, 2026. Where
no hourly observations qualify, check the original six-minute feed
for exact hours. Accept unique clock hours in UTC only, valid unflagged
readings, no rounding or filling gaps. Verify station ID, time zone,
units, interval, requested windows and flags. Record counts, longest
gaps, instrument depths, datum and positions. Report services returning
no data separately from missing sensors. Preserve time and SHA-256 of
each retrieval.

## Agency forecasts

Use only NOAA SSCOFS station forecasts for August 1 and December 1,
2026 at 03 UTC from the [earlier capture](../columbia_thermal_20261227/protocol.md).
Verify object times, forecast quantity, layers and duration. Record
nearest station, distance and depth. Verify the location against the
actual station identity and water body. Require distance at most 500 m,
same water body, known sensor immersion, complete vertical coordinates
and usable profile support for any future scored forecast. No adjacent
station, later issue or nowcast as a replacement. Report first usable
whole hour strictly after the actual publication timestamp.

## Decision

Keep all sites with at least three of four Augusts and the December
sample at 80% or better for later separate temperature trials.
Temperature comparisons require confirmed station identity and data.
Official comparisons additionally require the agency match. Errors,
holding and habitat classification each need predeclared methods.
Do not change Sturgeon or use any protected future observations.
