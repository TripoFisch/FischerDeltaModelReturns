# Do the radar and optical records support the same change in open water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mccormack-independent-water-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

None of the eight optical scenes has a qualified independent radar match. A class interpretation error and two different study footprints rule out treating the historical totals as a second measurement.

## Question

Can a separate archived water product confirm the timing and magnitude of open water at McCormack-Williamson, or is the comparison limited by scene and footprint mismatch?

## Method

Inventory only already authorized existing radar summaries and masks from the published flooded-ground studies. Require original dates, grids, observation support and clearly documented classification semantics. No retrieval, overwrite or use of protected dates. Check overlap with the eight previously open Sentinel scenes first.

Match the same tract and quantity within 24 hours and separately within three days as a sensitivity. If only one side has images, do not fabricate a spatial match. Compare only like quantities on sufficient support. Show unmatched records, unknown pixels and the result of using different footprint area conventions explicitly. If unidentifiable, register a separate follow-up instead of treating aggregate compatibility as validation.

Where same-time support allows, compare the fixed level and connected spill diagnostics and a high-risk seasonal footprint model. Do not fit an inferred opening speed, discharge, datum correction or gate operation using unlike sources. No deployment or promotion.

## Measured

Eligible dates, support and area, signed differences, ambiguity intervals, alignment, exclusions.

## Results

Of 13 historical summary records, none falls within 24 hours of an optical pass. The nearest is 31.074 hours away. Only February 22, 2025 has candidates within three days, both from February 24. The earlier written study lists nine passes, of which only one falls in that window.

On the February scene, 412 of 627 grid cells show majority open water. This gives 4.112 km², close to 4.119 km² when including fractions of cells. The historical description used just 439 cells, equivalent to 4.381 km² on this grid, compared with 6.257 km² today. The archived summary itself uses the larger grid.

The earlier correction disqualifies the legacy water classifications. No spatially matched raw classes and masks were available in the authorized evidence, so no radar area, bias or fitted opening was inferred. Independent runs produced identical crosswalks.

## Physics

Two things can change a reported area without any change in flood depth. A different map can change the extent being counted, and a different classification rule can change which pixels count as water.

## Prediction

No simultaneous independent target was established. This is an observation audit.

## Decision

Exclude these radar aggregates. Use the independently recorded river stage for a separate physical replay and retain the need for coincident, correctly classified water imagery.

## Limitations

Radar open water and optical water under vegetation differ. Earlier data used for analysis provide a diagnostic only.

## Reproduction

Run python tools/validation/mccormack_independent_water_20261230/compare.py twice from the project root. Both outputs must match cross.json. Four input hashes are included.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Two independent crosswalks matched. No unsupported radar comparison was retained.
- 2026-12-30 · Limited the public reading copy to the radar qualification and the table used in this comparison. The original repository input, its checksum and all numerical results are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mccormack-independent-water-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mccormack-independent-water-20261230.json)
