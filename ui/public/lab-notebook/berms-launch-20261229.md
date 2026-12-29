# Can the remaining island entrances get a trustworthy reciprocal face?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-launch-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Moving the launch one metre inside the wet passage preserved the same three supported branches. Two additional routes still failed.

## Question

Do launch points one metre inside the true shoreline restore the omitted approach on branches 463 and 543, or do competing mouths need distinct edges?

## Method

The neutral-node implementation retained three of five two-intersection passages. A branch on 463 returns through a different edge than its physical crossing. At one end of 543 there is no assigned face. Their other ends and neighboring branches stay visible. Use all five originally screened passages and the unchanged old assignments. Test the entire original, full and sleeve grids.

First place each launch one metre into water on its compiled axis using the exact intersection and a strict triangle lookup. Never project onto a nearest triangle across land. Second, project the midpoint of a crossed face a metre inward toward its wet triangle centroid. Test each with the runner’s own supplemental and nearest-contact rules, then independently fix the supplementary face to the exact intersection and check parcel return assignment with the complete continuous nearest-contact calculation. Keep existing contact checks exact. Quantify all launch displacements. Do not permit admission on the strength of a distant midpoint.

Test all subsets of the five candidates for compatibility of previously defined and new faces. Keep the three earlier supported paths available and prefer the compatible group with greatest eligible mapped length, subject to the same decision across the three grids. This is a deterministic selection on a geometry audit, not independent skill. Keep all attempted failures and names.

## Measured

Require unique supported faces, the same old mouth and nearest-return assignments at all points, old junctions and single cuts preserved, strict launch containment and no more than 25 m moved along the relevant passage or shore. Require positive physical length and separate chainage support under the earlier rule. No new route inside a locked edge or through an unmatched cut.

## Results

The study tested every nonempty subset of five candidates on three meshes, with and without forcing the geometric face.

Seven combinations using the channel-axis placement passed across all grids. The largest compatible group was 442, 464 and 528, restoring 3,810 m on the original grid and 3,717 m on the other grids.

Forcing the geometric face added no accepted branches. The inward edge-midpoint alternative supported no subset under the distance and return guards.

## Physics

Competing mouths require agreement across the entire face. Moving a launch alone cannot enforce that agreement.

## Prediction

Geometry screening only, with no empirical water-quality or flow score.

## Decision

Keep 463 and 543 out. Test the continuous branch and the three supported pairs in a future coupled Bay experiment.

## Limitations

A new subface would also need a production scheme for normal velocities, tracer return and support from depth data. A matched line cannot establish hydraulic head or subgrid wetting.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep 463 and 543 out. Test the continuous branch and the three supported pairs in a future coupled Bay experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-launch-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-launch-20261229.json)
