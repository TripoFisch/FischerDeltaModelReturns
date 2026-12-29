# Do channels receive a parcel on the way back through the same mouth?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-reciprocal-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A return edge exists for every ordinary cut, but one original-grid cut returns through the wrong physical face.

## Question

Does every outgoing channel handoff have a usable reciprocal Bay boundary edge on the correct bank?

## Method

Freeze the earlier 2021 SFBOFS mesh after Sturgeon’s mask, coarsening and configured East Bay cut. Keep a second comparison on its connected full-resolution counterpart and the earlier boundary-preserving alternative. Use the archived compiled Delta map lines and independently checked DWR centerlines. Keep network channel IDs distinct from zero-based element numbers. Validate the source geometry against the original hash and the compiled endpoints against the authorized historical input table. No calibration, future water data, or updates to a donor are allowed.

Use the original classifier, configured mouth edges, nearest-face supplements and actual return ownership convention. Inventory every cut or junction without an assigned return edge. Preserve the edge length, midpoint distance, maximum separation, channel ID, direction, boundary and ownership. Test every channel independently. Separate near cuts on a shared face from missing contacts and check whether a geometric crossing is inside a different component.

Compare two alternatives without adding arbitrary water. First, project each line to the exact intersected boundary edge and keep only a single unrelated bank at each endpoint. Second, subdivide a shared physical edge along its length at the midpoints between neighbouring projected channel contacts. Allocate its width exactly once across the candidate exchanges. Reserve existing cuts on the same segment and show unresolved coincident contacts as unsupported. Keep the earlier control assignment and report effects on all originally labeled mouths.

## Measured

Test opposite flow directions on each represented mouth using independent signed unit transfers. Each component must exchange equal and opposite amounts, both signed sums must close within 10⁻⁹ relative, and no face fraction can be assigned twice or be negative. Require no new unmatched contact and no loss of existing bidirectional representation. A useful extension must remove a missing or false route on both meshes. Keep cycle field and circulation validation separate.

## Results

The original configured mouths alone represent five of 25 cuts. Existing supplements provide some return at all 25.

Channel 470 and 471 intersect a shared face. The production assignment includes channel 470 at a different face instead. On the refined shore two contacts miss their physical face.

## Physics

A nearby edge can be across the channel or on a separate bend. Actual return location matters.

## Prediction

No parcel-weighted pollutant error was inferred from contact counts.

## Decision

Require the actual crossed face and its reverse direction for proposed handoffs.

## Limitations

These are geometric and algebraic tests. They cannot reproduce a tracer return in three-dimensional flow or establish the correct discharge at a new mouth.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Require the actual crossed face and its reverse direction for proposed handoffs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-reciprocal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-reciprocal-20261229.json)
