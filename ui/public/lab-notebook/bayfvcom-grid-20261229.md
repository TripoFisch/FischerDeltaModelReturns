# What shoreline and river interfaces does the Bay adapter actually use?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-grid-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Sturgeon's narrow-passage repair recovered the Redwood City gauge. Two small shoreline classifications still disagree.

## Question

Can the 2021 NOAA spatial grid reproduce the geometry and water paths used by Sturgeon’s current correction?

## Method

In the already archived January 2021 NOAA forecast catalogue, identify the first positive forecast lead of the 09 UTC cycle on 5 January. Record each request and byte count. Read the minimum grid metadata. Request only node positions x, y, longitude, latitude, nominal depth h, the FVCOM control area art1 and three-node connectivity nv. Use the exact degrees and zero-based conventions in the package reader. No dynamic variables and no other forecast day. No station or date selection based on measured skill.

Run the current Bay package’s mesh classification and coarsening with the active regional geometry settings on precisely this grid. Report fine and coarse connectivity, crossing and open edge classes, land leakage risk at breaks and the distance and class of gauges used by prior work. Compare area and depth moments and nearest triangles against the previously registered shoreline, including separated waterways at mapped islands. Keep unsupported points visible.

## Measured

Require all requested coordinate arrays, valid one-based topology, finite projected and geographic positions, area consistency and the expected connected wet graph with an open sea and Delta crossings. Distinguish any algorithmic projection approximation and spatial resolution limits. Withhold a geometry missing a material path. A static grid alone is not evidence of current or forecast accuracy.

## Results

With 40 island exclusions the retained fine survey contains 53,632 nodes and 101,404 triangles. The working coarse grid has 8,429 nodes and 13,163 triangles with positive sea and Delta interfaces.

Redwood City’s nearest supported triangle was 793 m away without the repair and 4.4 m away with it. All ten stations then passed the stricter triangle placement rule. The common strict water-gauge panel excludes Alameda because of the earlier survey.

## Physics

The present repair preserves the comparison gauges. Agreement on total area does not resolve every channel edge or establish connectivity of all shallow flats.

## Prediction

No forecast evaluated by placement alone. Both uncorrected-grid runs stop at Redwood City.

## Decision

Preserve the production geometry control and investigate the precise shoreline discrepancies in a separate test.

## Limitations

One archived grid represents one point in time. It need not agree with today’s shoreline, native issue bathymetry or estuarine freshwater boundaries. A coarsened mesh may still lose narrow openings.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the production geometry control and investigate the precise shoreline discrepancies in a separate test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-grid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bayfvcom-grid-20261229.json)
