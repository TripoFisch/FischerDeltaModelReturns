# Freshwater observations and route inventory

This is a retrospective measurement screen against the open [Delta development issues](../delta_heat_pulses_20261230/pulses.json). Only the discharge data are used. Each interval begins seven days before the printed start, includes the issue instant and ends 336 hours later. All times are UTC. The November 19 start was noon UTC, four hours later in the day than the other six starts. CDEC labels are fixed Pacific Standard Time in the [adapter](../../../python/fdmr_adapters/cdec.py), even when local civil time changes. [USGS discharge](../../../python/fdmr_adapters/usgs.py) is parameter 00060. CDEC discharge is sensor 20. Thermalito uses sensor 85 for the controlled release. Both sources have already been converted to cubic metres per second.

The [regional gauge list](../../../regions/sf-bay-delta/region.toml) determines the measurement and source. The geometry in the companion JSON files is built along the mapped river. The first measurement on a route is its head unless placed explicitly by its gauge distance. Distances in support.json refer to along-channel metres. Where a tributary lacks its own mapped reach, only the main river from its assigned junction contributes to its nominal travel time. This makes an upstream-gauge travel time incomplete on Bend and Colusa. For Orange Blossom Bridge, the original geometry uses the Goodwin release location as a proxy. The nominal Ripon route needs a check against the actual bridge.

## Locations and scope

- The outlet observation at Vernalis lies 1,495.1 m beyond the nominal centerline end at the channel-network handoff. This is the configured difference along the river. The study compares at the gauge, without equating its position to the handoff.
- The MST route is a separate physical branch test. It uses CDEC at Stevinson and the remaining Merced reach to the junction. We did not identify the absent USGS 11272500 series with that observation. The lower Feather path uses Boyd's Landing plus Bear. Boyd's Landing is below the Yuba junction, so there is no second addition of the Yuba.
- The whole San Joaquin route and the local portions overlap. Their results must never be added.
- The two source snapshots agree exactly on all scoped series including qualifiers and fetch stamps. A matching copy supplies no independent second measurement. The records were retrieved after the printed starts. Timing alone cannot certify forecast skill.

## Reproduction

Use the same two frozen gauge archives as the [quality path study](../delta_quality_paths_20261230/replay.md) and [thermal memory work](../delta_thermal_memory_20261230/README.md). OP is the archived operating gauges.sqlite and REF the November 19 reference observation gauges.sqlite. Both must be trusted frozen files. The script opens them immutable and read-only, selects only the listed stations, discharge parameters and authorized dates and records a SHA-256 per window and gauge. Hashes include measurement time, value, qualifier, fetch time and unit. No individual observations are redistributed.

Run from the source root in the project Python environment with the private input file paths set and a fresh private OUT directory.

~~~sh
V=tools/validation
A=$V/budget216_sources_20261230
export PYTHONPATH="$PWD:$PWD/python:$PWD/$A:$PYTHONPATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python -B -m pytest -p no:cacheprovider -q "$A/check_sources.py"
python -B "$A/source_case.py" "$OP" "$REF" "$OUT/support.json"
cmp "$A/support.json" "$OUT/support.json"
~~~

The public files allow inspection of station assignment, clocks and support. Exact in-memory numerical reproduction additionally needs the original observations. A newer archive can contain revisions.
