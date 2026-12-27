# Can we check Humboldt Bay habitat against real water samples?

Registered December 27, 2026 UTC on 93d1287a1ea43464a6ada6508c29091f4e0bf1c7. The
[regional habitat file](../../../regions/humboldt-bay/fishing.toml)
uses salinity and water temperature together for California halibut
and protected green sturgeon. Its published tidal water lacks a
temperature field. A [dimensional correction](../network_salt_units_20261227/README.md)
returned fixed salinity assumptions to the intended scale. The actual
temperatures and concentrations inside this bay remain untested.

## Inventory before modelling

Check the USGS Humboldt Bay water quality study and its public station
archive from 2016 through 2019. Include every in-bay study station,
along with the NOAA North Spit gauge 9418767. Look for original water
temperature, reported salinity and specific conductance, source flags,
sampling depth and location. Check what still operates in the bay in
2026. Include August 2023, 2024, 2025, 2026 and December 1–25, 2026 in
the North Spit temperature inventory to compare summertime and recent
support. Use the agency hourly water temperature product at exact UTC
hours and fall back to six-minute readings at exact hours when absent.
Require metric units, distinct times and clear source flags. Do not
substitute air temperatures, sea levels, daily spot readings or different
gages. Treat daily aggregates and instantaneous samples separately.

For the earlier USGS archive, identify units, access and quality status
before attempting any comparison. Preserve original files privately,
source URLs, acquisition times and digests. If a source is inaccessible,
record the limitation and investigate any equivalent agency archive
of the same measurements. Do not derive practical salinity directly
from conductance without the required inputs and an explicit plan.
Map sites to the original [tidal network](../../../regions/humboldt-bay/tidal.toml)
using station coordinates. Inspect channel connectivity and measurement
depth, separate exterior and interior monitoring, and keep all uncertain
matches visible. A comparison point must be within 1,500 metres of a
channel on the same connected water body, without a land crossing.

## Limits

Require at least 80% of the stated clock in two nonoverlapping full
months at one eligible site for a later point study. Require at least
two separate locations including one interior site for a spatial test.
Indicate a shorter record where applicable. A station used for salt
or heat forcing cannot validate the same quantity. Check whether a
regional competitor supplies an archived temperature or salinity
forecast at locations with observations. Distinguish modelled replays
and archives from genuine dated forecasts. Do not infer a win when
a product is missing. No error calculation, fitting or adoption
here. Register transport, weather, persistence and biological trials
separately before scoring. No access to sealed verification data, no
fish or fishing advice and no inference about actual catch rates.
