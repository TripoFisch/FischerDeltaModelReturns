# Is a turn in the channel or in the drawing?

Registered 29 December 2026 UTC after [the turn-history test](bend-memory-plan.md).
The largest diagnostic pressure on 522 occurs close to the first
endpoint. The positive pressure peaks on 511 and 512 coincide.
The package producer, python/fdmr_plugins/dsm2/grid.py, extends
the supplied lines to schematic node coordinates, then retains
at most 24 points per line. Test the effect of both operations.
Neither overland shortcuts nor a near-zero-distance node join
are hydraulic turns.

## Evidence

Use California DWR's [DSM2 georeferenced model grids](https://data.ca.gov/%40california-department-of-water-resources/dsm2-georeferenced-model-grids),
April 16, 2026 historical shapefiles. The model configuration
references the internal file stem i12_DSM2_Grid_V2020-04-16_Hist_.
Require the known six member digests for centerlines and nodes
(shape, attributes and projection) already recorded by the
earlier station [geometry audit](../salinity_matched_reference/geometry-audit.json).
Do not use the data if identifiers, member integrity or coordinate
reference fail. No gauge responses, forecast products, hydraulic
scores or held periods enter this test. If unavailable, retain
the published geometry analysis as a warning only.

Keep the fourteen centerlines in the previous turn-history test.
Use projected DWR coordinates, the 10 m bed survey and the same
water levels and support tests. Check the geometric operations
against the actual extract. Orient the line by both end nodes.
Treat any multiple parts, large junction gap or alignment failure
as explicit support limitations. Compare these forms.

1. Published line, in the projection used previously.
2. Full line with orientation, coordinate rounding and node
   attachments as in the producer, before thinning.
3. Same full line without synthetic end pieces.
4. Native DWR vertices without the rounding or extra connectors.
5. The thinned version without synthetic end pieces. Do not
   silently replace deleted vertices with substitutes.

For 511 start at the coordinate on the published line that
defined the original narrow entrance and map it to each source
path by closest projected distance. Abort comparisons if the
mapped entrance is over half a width away.

Review available [California NAIP 2022 orthophotography](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer)
at the strongest indicated endpoints of 511, 512, 522, 465
and at the narrow 476 and 477 reaches. Reuse coverage at
coincident junctions. Record the bounds and hashes. Distinguish
a bend along the visible bank from an inlet, outlet, structure,
tidal flat, natural junction or unsupported connector. The
dated image can establish approximate form only. It cannot
establish present bed depth or operating state. Do not redraw
the line or infer a pressure sign from pixels alone.

## Comparisons

Recompute wet length, tails, vector costs and pressure extreme
on all supported forms. A 25% relative difference, one width
of junction offset, over 20% terminal energy or failure of
the earlier wet-support screen disqualifies transfer of a
published-line coefficient. Also report absolute differences
where the reference is small. Require reproduction of the
previous 1 m results on the published geometry. No loss
parameters, stage response or model forecasts are selected.
Keep all source, orientation and clipping assumptions visible.
A new experiment is necessary before using original lines for
routing or changing model parameters.
