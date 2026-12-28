# Where do modelled channels and the drawn shoreline disagree?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-shoreline-support-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

Of 46,370 Bay–Delta test positions, 14,466 lacked support in the mapped water before the bank check. A strict check kept 35,862 and left 10,508 gaps. Narrow streams often appear only as lines.

## Question

Do the river routes and visible water particles follow mapped water, including the Sacramento and its tributaries?

## Method

Separate model channel geometry, display support and the final browser positions. Audit all nine regions. Examine the Bay–Delta first. Compare the existing geometry against local water evidence.

## Measured

By reach, record known support, untested areas, bank conflicts and the effects on visible water and tracer paths.

## Results

Of 46,370 Bay–Delta test positions, 14,466 lacked support in the mapped water before the bank check. A strict check kept 35,862 and left 10,508 gaps. Narrow streams often appear only as lines.

The new asset uses 6,686 zoom-14 tiles with 7,874 mapped water polygons and 3,037 line features along 15 routed rivers, the Delta, Bay and coast. The covered aqueduct reach was excluded. Each river and Delta element was sampled at three locations for a separate width check.

Of 5,538 sampled sections, 3,410 had a mapped polygon at the centre, 570 had line support alone and 1,558 lacked both. Sixty-six polygon sections supported less than half the nominal width. Forty-four were in the Delta. The independent shoreline check found 229 cut edges within 25 m of a mapped shore, including 50 sections with both edges nearby. Inspect Delta channels 296, 486 and 503 first.

The Chrome and Edge probes used locally archived geometry for all nine regions. Mesh and network sampling checks display support only where the region has it. The Redding views use the same basemap and markers.

## Physics

Connected water constrains ambient markers. A shoreline cannot establish submerged area, bank elevation or the amount of water in storage. Tracers keep their modeled positions even when the background is unsupported.

## Prediction

The display test has no forecast skill result. The strict version still left many blank stretches in tributaries.

## Decision

Retain the mapped evidence and polygon checks locally. Follow up only where a narrow stream has a unique mapped crossing near the model axis.

## Limitations

Map and model dates differ. The map derives from existing OpenStreetMap features and can omit real or seasonal water. The shoreline layer is geographically limited. The same mask checks the renderer so zero violations alone cannot validate the coastline.

The saved geometry is from December 25 and the test samples use artificial particle values. The Redding comparison shows the final constrained version after the line follow-up.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the mapped evidence and polygon checks locally. Follow up only where a narrow stream has a unique mapped crossing near the model axis.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-shoreline-support-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-shoreline-support-20261227.json)
