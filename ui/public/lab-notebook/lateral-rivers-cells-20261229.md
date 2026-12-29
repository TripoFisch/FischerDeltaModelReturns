# Can a strip solver exactly represent a surveyed channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-cells-20261229.html) · Cross-section flow · 2026-12-29 · completed

The new lateral grid reproduced measured-section geometry without creating a path through dry ground.

## Question

Wetted area, width and wall length control depth, drag and exchange. Does a clipped cross-section grid capture them together?

## Method

Form contiguous submerged strips from each ordered survey polyline. Clip sloping beds at the water line. Preserve vertical walls and steps, disconnected wet strips and ridges. Split at registered zone edges. Compare exact volume, surface width and wetted perimeter against independent analytic simple sections and the previous development geometries. Test zero and barely flooded benches, dry ridges, vertical walls and mirror images.

## Measured

Require positive dimensions on each wet cell, no interior dry connection, no double-counted vertical face and better than one part per million agreement in area, width and wetted perimeter on the analytic checks. Track every unsupported or open section.

## Results

Across 18 laboratory sections the clipped strip geometry matched the independent area, water width and wetted perimeter calculations to within one billionth in their dimensional units.

An isolated test valley contributed no core flow until the level passed its dividing ridge. At water depth 0.25 metre, connected area was 0.25 square metre against 1.00 if both independent pools were counted. Equality checks included a barely flooded shelf and a vertical step.

## Physics

A boundary that carries no flow still matters for wetted perimeter. Water touching at one dry point cannot exchange momentum across it.

## Prediction

Geometry invariants establish numerical consistency. They do not measure river forecast skill.

## Decision

Retain the ordered profile and shoreline tests for subsequent research.

## Limitations

Retrospective field and laboratory hydraulics from Wark's 1993 public Glasgow thesis. Only source metadata and a few example measurement fragments were inspected before registration. The earlier Wallingford, Myers and Newcastle laboratory trials are development evidence. Their published measurements are reused openly as such. British field rating curves are a separate cross-site transfer test without chronological claims. The author's roughness choices and stage-discharge values can be dependent. No 2025 or protected Bay periods, production edits or new observations of live rivers.

Isolated hydraulic research with measured boundary data. No forecast skill or production change follows.

## Reproduction

Use an isolated workspace and restore the separately archived published thesis and source receipt. Follow the offline instructions, then run python -B verify_lateral.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-cells-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lateral-rivers-cells-20261229.json)
