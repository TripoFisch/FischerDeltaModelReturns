# Will polygon repair silently move the shoreline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-topology-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Repairing one self-intersecting water polygon for the overlay changed no cell in the comparison window.

## Question

Can the independent hydrographic key check survive a source ring that fails geometry validation?

## Method

For each invalid geometry compare the original all-touched 10 m mask with its explicit GEOS linework make-valid result, keeping only polygonal parts for hydrographic area. Require identical masks in this test window and identical point containment at the station using independent ring and polygon tests before overlap is measured. Require an exact area identifier on any link used for exclusion. No edits to parent sources.

Retain validity explanations, count changed pixels, compare original polygon position by raster cells, compare named flow centreline membership and check identifiers independently of polygon repair. If the check fails constrain conclusions to the identifier and raster masks only.

## Measured

Report all invalid geometries and defects. A mismatched pair or disagreement in the station test is unresolved evidence. Do not use a repaired boundary for any form of production change.

## Results

The initial validity check stopped on the Sacramento River polygon. Its projected ring crossed itself outside the local clip.

Explicit GEOS linework repair gave a valid multipolygon. The total area change was about 0.000011 square metres. All original and repaired all-touched 10 m cells in this window matched.

An independent ray crossing test and raster lookup both put the gauge outside the river. Its named flow line agrees by feature identifier and has approximately 1,508 m within the local polygon.

## Physics

The local geometry is sufficient to distinguish a separate water body despite a remote ring error.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Use the checked analytic overlay only for this research window. Keep the original source and its hash unchanged.

## Limitations

A local match does not establish the integrity of the complete source polygon or its original survey.

Agreement at this resolution does not certify the original lines outside the study window. No polygon edit was made to the model.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:51:54.295845+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-topology-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-topology-20261230.json)
