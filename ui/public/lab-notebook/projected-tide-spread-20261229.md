# Can horizontal momentum diffusion or delayed return separate a physical wake from numerical feedback?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-spread-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Two moving slabs reduced step sensitivity by almost an order of magnitude. They still produced twice as many false alarms as the common velocity in the fast near field.

## Question

The faster experiment is sensitive to sharp velocity gradients. Does exchange across water columns need explicit damping?

## Method

With exact continuity, compare adding symmetric molecular diffusion across wet horizontal faces against using a fixed depth-coherent velocity departure shape proportional to the simulated lower-minus-mean velocity. Use the latter as a two-slab advecting speed only, retaining all 24 levels for both transported components. Repeat the slab method with horizontal diffusion. Keep momentum flux internal and add diffusion to the donor stability constraint.

## Measured

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and compare transport to the earlier bulk and return methods at the same cutoff.

## Results

With horizontal molecular diffusion the fast near-island error changed from 4.107 to 4.096 mm/s. Near detections increased from 4,744 to 4,793 but false calls rose from 24,182 to 24,442.

The two-slab estimate gave 4.088 mm/s and 24,845 false calls, or 4.074 and 24,642 with horizontal diffusion. Its refinement change fell to 0.110 or 0.103 mm/s RMS, compared with 1.053 for all levels.

In Run24 the laterally diffusive full calculation gave 0.646 mm/s near the island, detected 4,158 of 5,363 and cut false calls from 2,473 to 2,465. Far false calls rose from 6,675 to 6,786.

## Physics

Simpler transport speeds cut sensitivity to fast vertical exchange. The horizontal molecular term is too weak to supply the missing mechanism in the stronger wake.

## Prediction

Neither alternative met the joint requirements in both speed regimes.

## Decision

Reject both as replacements. Test the geometry of the velocity observation and the turbulence retained by these camera averages.

## Limitations

The two-slab option still resolves vertical diffusion on all 24 levels. It tests only the speed used to carry momentum.

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-spread-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/projected-tide-spread-20261229.json)
