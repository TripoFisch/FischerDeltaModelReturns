# Can a boundary edge send part of a return flow into a different branch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-corners-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

About 662 m of the original handoff edges can send a parcel to a different contact than the flow correction uses.

## Question

Does assignment by edge midpoint during discharge correction agree with the nearest crossing for returning parcels everywhere along the edge?

## Method

Freeze the earlier 2021 SFBOFS mesh after Sturgeon’s mask, coarsening and configured East Bay cut. Keep a second comparison on its connected full-resolution counterpart and the earlier boundary-preserving alternative. Use the archived compiled Delta map lines and independently checked DWR centerlines. Keep network channel IDs distinct from zero-based element numbers. Validate the source geometry against the original hash and the compiled endpoints against the authorized historical input table. No calibration, future water data, or updates to a donor are allowed.

The runner matches a boundary face to the nearest crossing at its midpoint. The transport code asks for the nearest crossing at a parcel’s encounter. Evaluate the nearest crossing over each entire classified handoff segment in projected solver coordinates, with ties going to the first crossing. Compute the lower envelope of point-to-segment squared distance by linear clipping along the segment. Compare against midpoint ownership and dense direct sampling. Separate the raw classified mouths, supplemented faces, and independent geometric alternatives.

Record any split length, distances and the affected channel IDs. Test identical target points, a near corner, a crossing on the opposite bank, equal thirds and reversed edge order. Compare row sums with the unsplit length. Use only geometry, never assign a probability of contact or claim an observed flux without velocity data.

## Measured

Require computed fractions to sum to one within 10⁻⁹ for each face, no duplicate assignment at positive length and set agreement with independent sampling away from ties. Report all discrepancies, including any unmatched assigned edge. Different mouths at either side of a long face deserve follow-up if present in both the native and simplified representations.

## Results

Six original edges split between nearest contacts. About 71 m of one 199 m edge is assigned differently near channels 470 and 471.

On the other meshes the disputed lengths are 400 and 367 m. Fractional allocation by geometric crossings reduces the three totals to 585, 320 and 320 m while preserving 25 contacts.

## Physics

The point used for the return is different from the midpoint used in flow correction. Positions along one face can have different nearest channels.

## Prediction

Lengths do not measure volume or mass. An actual velocity field is needed to determine exchange.

## Decision

Keep fractional allocation as a geometric control. Do not assume it resolves the mismatch.

## Limitations

Position-based routing can depend on direction and the integration scheme. A geometric fraction is not the actual fraction of volume or mass handed to another branch.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep fractional allocation as a geometric control. Do not assume it resolves the mismatch.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-corners-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-corners-20261229.json)
