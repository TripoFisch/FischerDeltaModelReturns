# Can a boundary edge send part of a return flow into a different branch?

Does assignment by edge midpoint during discharge correction agree with the nearest crossing for returning parcels everywhere along the edge?

## Design

Freeze the earlier 2021 SFBOFS mesh after Sturgeon’s mask, coarsening and configured East Bay cut. Keep a second comparison on its connected full-resolution counterpart and the earlier boundary-preserving alternative. Use the archived compiled Delta map lines and independently checked DWR centerlines. Keep network channel IDs distinct from zero-based element numbers. Validate the source geometry against the original hash and the compiled endpoints against the authorized historical input table. No calibration, future water data, or updates to a donor are allowed.

The runner matches a boundary face to the nearest crossing at its midpoint. The transport code asks for the nearest crossing at a parcel’s encounter. Evaluate the nearest crossing over each entire classified handoff segment in projected solver coordinates, with ties going to the first crossing. Compute the lower envelope of point-to-segment squared distance by linear clipping along the segment. Compare against midpoint ownership and dense direct sampling. Separate the raw classified mouths, supplemented faces, and independent geometric alternatives.

Record any split length, distances and the affected channel IDs. Test identical target points, a near corner, a crossing on the opposite bank, equal thirds and reversed edge order. Compare row sums with the unsplit length. Use only geometry, never assign a probability of contact or claim an observed flux without velocity data.

## Evidence and decision

Require computed fractions to sum to one within 10⁻⁹ for each face, no duplicate assignment at positive length and set agreement with independent sampling away from ties. Report all discrepancies, including any unmatched assigned edge. Different mouths at either side of a long face deserve follow-up if present in both the native and simplified representations.

## Calendar and protection

Offline Sturgeon 2.1.3 research on the designated local model guest with a single CPU and 3 GiB memory, except the isolated public document retrieval. Earlier 2021 Bay geometry, 2022 aerial inspections, 2026 DWR map and model inputs are already approved for development. Reserve the 2005 measured discharge graph for a frozen equation test, if recoverable. No 2025, C97, USGS API calls, new operational or protected station series. Preserve all historical inputs, releases and configurations. No website, live map or production changes.

## Limits

Position-based routing can depend on direction and the integration scheme. A geometric fraction is not the actual fraction of volume or mass handed to another branch.
