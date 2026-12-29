# What shoreline and river interfaces does the Bay adapter actually use?

Can the 2021 NOAA spatial grid reproduce the geometry and water paths used by Sturgeon’s current correction?

## Design

In the already archived January 2021 NOAA forecast catalogue, identify the first positive forecast lead of the 09 UTC cycle on 5 January. Record each request and byte count. Read the minimum grid metadata. Request only node positions x, y, longitude, latitude, nominal depth h, the FVCOM control area art1 and three-node connectivity nv. Use the exact degrees and zero-based conventions in the package reader. No dynamic variables and no other forecast day. No station or date selection based on measured skill.

Run the current Bay package’s mesh classification and coarsening with the active regional geometry settings on precisely this grid. Report fine and coarse connectivity, crossing and open edge classes, land leakage risk at breaks and the distance and class of gauges used by prior work. Compare area and depth moments and nearest triangles against the previously registered shoreline, including separated waterways at mapped islands. Keep unsupported points visible.

## Evidence and decision

Require all requested coordinate arrays, valid one-based topology, finite projected and geographic positions, area consistency and the expected connected wet graph with an open sea and Delta crossings. Distinguish any algorithmic projection approximation and spatial resolution limits. Withhold a geometry missing a material path. A static grid alone is not evidence of current or forecast accuracy.

## Calendar and protection

Offline, research-only evaluation of Sturgeon's San Francisco Bay geometry and current correction. Keep the existing Bay forecast, production region files and previous research unchanged. Reuse the NOAA NCEI January 2021 public catalogue recovered in the Bay shelf experiment. Allow bounded, verified public DAP requests for one 5 January 2021 09 UTC spatial forecast file and its metadata. Total response allowance 12,000,000 bytes, including failed or partial requests at their reserved sizes. No hydrodynamic variables or observation targets, salinity, temperature, moving water levels, annual windows, protected data or 2025 resources may be queried in the mesh acquisition. Run all hydraulic calculations only on the designated compute guest. No deployment.

## Limits

One archived grid represents one point in time. It need not agree with today’s shoreline, native issue bathymetry or estuarine freshwater boundaries. A coarsened mesh may still lose narrow openings.
