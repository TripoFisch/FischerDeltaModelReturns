# Can we recover the static NOAA grid from the same cycle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-archive-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The historical NOAA nominal nowcast file contains the static geometry needed by the Bay adapter. The matched spatial forecast file is unavailable.

## Question

The January NCEI catalogue contains forecast stations but no spatial forecast files. Can the static geometry in the same cycle’s n000 file answer the adapter question?

## Method

Record the failed positive-forecast-lead lookup and confirm the n000 entry in the exact January catalogue. Keep the same seven grid arrays and identical coarsening protocol. Read no hydrodynamic field or station series from the archive. The grid is a historical representation, with no assertion of equivalence to a separately stored current forecast. If the server cannot isolate all seven variables or a material cross-section is absent, retain the failure and withhold transfer.

Run the current Bay package’s mesh classification and coarsening with the active regional geometry settings on precisely this grid. Report fine and coarse connectivity, crossing and open edge classes, land leakage risk at breaks and the distance and class of gauges used by prior work. Compare area and depth moments and nearest triangles against the previously registered shoreline, including separated waterways at mapped islands. Keep unsupported points visible.

## Measured

Require all requested coordinate arrays, valid one-based topology, finite projected and geographic positions, area consistency and the expected connected wet graph with an open sea and Delta crossings. Distinguish any algorithmic projection approximation and spatial resolution limits. Withhold a geometry missing a material path. A static grid alone is not evidence of current or forecast accuracy.

## Results

The 5 January 2021 09 UTC catalogue listed a station forecast and no spatial forecast file for that cycle. We read only static geometry and its metadata. The geometry response held 2,526,412 bytes.

The source had 54,120 vertices and 102,264 triangles. The projected triangle sum and nodal control area differed by 0.088%, within the 0.5% check.

## Physics

The archive is sufficient to test the mesh adapter, its regional cut and the linked physical calculation. Applying the same mesh to later replays ignores geometry changes.

## Prediction

No competing model forecast, velocity or station observation was read from the field file.

## Decision

Accept these immutable geometry inputs for the research reconstruction. Do not interpret the file as a matched issued forecast.

## Limitations

One archived grid represents one point in time. It need not agree with today’s shoreline, native issue bathymetry or estuarine freshwater boundaries. A coarsened mesh may still lose narrow openings.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Accept these immutable geometry inputs for the research reconstruction. Do not interpret the file as a matched issued forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-archive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bayfvcom-archive-20261229.json)
