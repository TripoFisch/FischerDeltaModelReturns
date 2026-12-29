# Do the two channel ends tell us where a parcel changes hands?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-segments-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Endpoint assignment leaves 5,596 m of mapped channels uncovered and 2,529 m covered twice on the original Bay mesh.

## Question

Does a channel leave the Bay and return between two ends, creating a missing or duplicated segment under the current join?

## Method

Freeze the earlier 2021 SFBOFS mesh after Sturgeon’s mask, coarsening and configured East Bay cut. Keep a second comparison on its connected full-resolution counterpart and the earlier boundary-preserving alternative. Use the archived compiled Delta map lines and independently checked DWR centerlines. Keep network channel IDs distinct from zero-based element numbers. Validate the source geometry against the original hash and the compiled endpoints against the authorized historical input table. No calibration, future water data, or updates to a donor are allowed.

Reconstruct the exact delivery intervals implied by the current owned, cut and junction rules, including their finite sampling. Compare with all line segments inside and outside the Bay support by exact polygon intersection. Report the length the network omits while the line lies outside, and the length it retains while inside. Preserve uncertainty about centerlines that leave both water masks. Use mapped-water intersection as an independent support screen. Include all network lines and highlight the named three patches. Report all differences, plus lengths more than one 60 m terrain pixel to separate small discrepancies.

Check a single cut, a crossing between outside endpoints, two interior endpoints separated by dry land, a tangent, a line on a boundary and a split at multiple islands on synthetic fixtures. Preserve every interval in a mutually exclusive partition. Compare the two earlier protected-shore meshes and the legacy coarsened one.

## Measured

Require length partitions to the larger of 10⁻⁶ relative and 1 mm, valid and unique ownership transitions, matching earlier patch areas, and explicit counts for channels not drawn. A discrepancy above 60 m on two meshes with agreement from the original DWR line and a mapped wet segment merits follow-up. Smaller or unsupported errors remain separate.

## Results

The full mesh retains 5,230 m of omissions and 2,529 m of overlaps. Eleven branches have supported discrepancies exceeding 60 m on all three meshes.

Channel 442 alone contributes 3,055 m to the original omission. Both mapped ends lie inside Bay water while the middle crosses outside.

An initial reader stopped at a discarded JSON import. The replay restored the alias without editing the registered source.

## Physics

This is ownership of centerline length for display and tracking. The network hydraulic calculation can still carry flow through a hidden channel.

## Prediction

No evidence of a particular mass or forecast error follows from the length audit.

## Decision

Use measured shoreline intersections to test admissions. Preserve all ambiguous and unmatched cases.

## Limitations

A correct mathematical intersection cannot resolve a survey bias or a simplified line through land. A split changes ownership of trajectories and may also require additional physical boundary conditions.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use measured shoreline intersections to test admissions. Preserve all ambiguous and unmatched cases.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-segments-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-segments-20261229.json)
