# Can we recover the static NOAA grid from the same cycle?

The January NCEI catalogue contains forecast stations but no spatial forecast files. Can the static geometry in the same cycle’s n000 file answer the adapter question?

## Design

Record the failed positive-forecast-lead lookup and confirm the n000 entry in the exact January catalogue. Keep the same seven grid arrays and identical coarsening protocol. Read no hydrodynamic field or station series from the archive. The grid is a historical representation, with no assertion of equivalence to a separately stored current forecast. If the server cannot isolate all seven variables or a material cross-section is absent, retain the failure and withhold transfer.

Run the current Bay package’s mesh classification and coarsening with the active regional geometry settings on precisely this grid. Report fine and coarse connectivity, crossing and open edge classes, land leakage risk at breaks and the distance and class of gauges used by prior work. Compare area and depth moments and nearest triangles against the previously registered shoreline, including separated waterways at mapped islands. Keep unsupported points visible.

## Evidence and decision

Require all requested coordinate arrays, valid one-based topology, finite projected and geographic positions, area consistency and the expected connected wet graph with an open sea and Delta crossings. Distinguish any algorithmic projection approximation and spatial resolution limits. Withhold a geometry missing a material path. A static grid alone is not evidence of current or forecast accuracy.

## Calendar and protection

Offline, research-only evaluation of Sturgeon's San Francisco Bay geometry and current correction. Keep the existing Bay forecast, production region files and previous research unchanged. Reuse the NOAA NCEI January 2021 public catalogue recovered in the Bay shelf experiment. Allow bounded, verified public DAP requests for one 5 January 2021 09 UTC static grid from the n000 spatial file and its metadata. Total response allowance 12,000,000 bytes, including failed or partial requests at their reserved sizes. No hydrodynamic variables or observation targets, salinity, temperature, moving water levels, annual windows, protected data or 2025 resources may be queried in the mesh acquisition. Run all hydraulic calculations only on the designated compute guest. No deployment.

## Limits

One archived grid represents one point in time. It need not agree with today’s shoreline, native issue bathymetry or estuarine freshwater boundaries. A coarsened mesh may still lose narrow openings.
