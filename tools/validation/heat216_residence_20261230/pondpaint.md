# Does the published pool geometry cover the same water as the browser particles?

Registered 2026-12-30T16:35:17.111713+00:00.

When the viewer closes each outline fragment as its own polygon, how much mapped water and how many holes change?

The [edge closure test](pondoutline.md) examined crossing parity. The browser emits a separate GeoJSON exterior for every stored piece. A union can hide holes or leave some islands out even if parity is correct. These checks describe submitted geometry, not actual pixels.

Follow the exact exterior construction in the map and editor. Count invalid exterior rings, MultiPolygon validity, overlap, and fraction of published points covered by the union of the exteriors. Where a ring self-intersects, report that limitation and use polygonal components of a geometric validity repair only for an explicitly labeled sensitivity. Use UTM 10N and account for voids separately. Compare the union area with the independently archived display-grid area for each stored pool. Repeat on points more than 15 m from all edges, excluding the normal simplification zone. Require no invalid components, at least 99% point coverage, and area within ten percent before considering this display interpretation suitable for a water mask. No actual browser run, no alteration to published geometry, and no inference about simulated channel temperature.

See [shared controls and decision criteria](design.md).
