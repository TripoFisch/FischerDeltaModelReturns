# Can the visible shoreline replace missing relief without manufacturing a better hydrograph?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-distance-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Retreating toward the center of the previous wet patch conserved projected area but made shoreline predictions much worse.

## Question

Does retreating toward the center of earlier flooded patches move the same remaining water to more realistic locations at New Hope?

## Method

Keep the previous mapped hydraulic computation and all issue-time water and volume trajectories unaltered. Test a shadow rendering only. Work on cells supported at issue, inside the known footprint and dry at both 1985 controls. Keep the unchanged mapped projection elsewhere. For each four-connected issue-wet patch compute its mapped projected area from that realization without inspecting any target classification. Redistribute only that same visible area within that same patch. Never draw water from any other patch or change total withdrawal. Use the union of active cells as one comparison zone and report core and margin scores separately.

Carry the exact Woodland ordering function and tie rules where supported. Use the nearest observed dry ground and compare interior-first with margin-first and uniform fractional cover. Preserve the mapped area per patch by applying the observed share of mapped cover within that patch. Carry the original hydraulic budget independently. Under an equivalent mean depth the volume change attributable to ordering must be zero. Flag every addition on fully dry modeled ground as a hydraulic conflict and do not change the native volume.

Compare these methods to the earlier mapped projection and the last observed classification where clear. Use the prior lead times, complementary target halves, two rates and both optical supports. Keep all three transitions including the final almost dry case. Require a decrease in both false-wet and missed-water errors without worsening the other, lower squared error, improving both April transitions at both rates and supports without losses in May or systematic margin harm. An already mapped dry cell cannot become hydraulically supplied by image rank alone.

## Measured

Report affected sample counts, overprediction, misses, fraction error, identity and permuted-mask controls, and independent checks on area and volume. Retain all failed and inconclusive views. Do not alter the solver.

## Results

For the 6 April fixed-loss comparison, area-ranked retreat gave 4,366 mistakes, a uniform fraction gave 5,200 and margin-first retention gave 9,866. The existing terrain calculation made 959.

On 22 April the corresponding results were 6,274, 5,341, 8,187 and 1,350. Holding the earlier image made 12,193 mistakes. The surface ordering also failed for the prior-loss calculations.

The largest per-patch area difference stayed below 0.000000007 square metres. Under equal mean thickness the equivalent volume differences stayed below 0.000000012 cubic metres. Yet one tested placement put some fractional cover on 11,915 fully dry modeled cells.

## Physics

Preserving total water or apparent area is insufficient when the candidate changes where that water can exist. The high-resolution elevation surface contains information lost by ranking solely on the prior shoreline.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Reject free redistribution. Restrict the next comparison to already mixed cells. Do not add water to a modeled dry area.

## Limitations

Water appearance and actual depth are different. Uniform depth is an accounting equivalent. This cannot validate an unsurveyed drain, hydraulic connectivity or emergency operations.

The same ranking rule was implemented independently for this flood without importing another site calibration or score. Equivalent depth is an accounting assumption, never an inferred local hydraulic depth.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:12:58.838914+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-distance-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-distance-20261230.json)
