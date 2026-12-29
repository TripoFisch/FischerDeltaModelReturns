# Can a revised marsh grid reach all five surveyed crossings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bradmoor-grid-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A 45 m grid reached all five restored openings without touching a represented slough. The two coarser grids missed one target apiece. The new ground can store roughly one third more tidal water than the earlier layout.

## Question

Can the newly located banks and public terrain support the five Bradmoor cuts without adding water where the model already represents it?

## Method

Use the registered design perimeter and gauge-independent terrain. Check the earlier grid spacing, a half-cell shift and a 45 m mesh. Bound submerged ground through explicit shallow-floor assumptions.

## Measured

Five opening offsets, alignment with the original levees, mapped and modeled area, active connections, simulated static tidal prism and sensitivity to the unknown submerged floor.

## Results

The original 60 m spacing missed EB5 by 123.3 m, just outside its 120 m limit. Shifting the mesh reduced that error to 92 m but missed the EB8 alongshore limit by 5.5 m.

Every target on the 45 m grid met the cross-bank, alignment and alongshore tests. Opening-edge offsets were 21–79 m. The serving model nodes still lie 217–709 m from those cells.

The connected patch has 797 cells occupying 1.614 km² in the model. All cells stayed within the traced levee. None overlapped mapped outer slough water and all existing ground blocks stayed separate. Mixed cells still covered 2.12 hectares classified as non-tidal.

A free rise from +0.5 to +1.5 m gives a static volume change of 1.418 million m³ for the shallower floor and 1.443 million for the lower floor. The old grid gave 1.075 million. A completed tide may exchange much less water. The survey cannot verify submerged bed elevations.

## Physics

The post-construction surface identifies more shallow accommodation than the old grid. Close registration still leaves unresolved openings, interior sill heights, small embankments and the travel distance to the model junctions.

## Prediction

The grid has passed a geometry check. Its effect on salt or tide timing has yet to be measured.

## Decision

Use the 45 m grid only in the next research experiment. Reject direct use of either 60 m version. Keep both floor alternatives explicit and test resistance in mapped emergent vegetation.

## Limitations

A terrain survey cannot see below water. A cell-average ground height approximates finer channels and embankments. The graph nodes still limit hydraulic accuracy.

## Reproduction

Complete the design and survey prerequisites, then follow grid-guide.md. The grid review includes activation counts, location acceptance and area verification.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all three meshes and an independent map check. One review stopped on sub-picometre rounding and a second on two remote Cosumnes width omissions. The clarified checks and unchanged surfaces are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bradmoor-grid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-bradmoor-grid-20261229.json)
