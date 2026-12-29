# Does small-scale vertical structure destabilize the return flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-carrier-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A simplified vertical current gave the closest match in the slow wake. In faster water it more than doubled false calls of returning flow compared with moving all layers at one speed.

## Question

Can the velocity that moves water be simpler than the momentum that moves with it?

## Method

Compare the original 24-layer common-speed and fully varying donor transports on the two recorded wakes. For the carrier alone project the velocity anomaly onto the first one, two or four orthogonal cosine modes through the water column. They have zero depth mean. Transport the original unfiltered momentum through each face with these velocities and close continuity vertically. Keep the original pressure projection, viscosity, bed and image sampling. Verify projection mean and norm and retain the full error and flow timing tables.

## Measured

At the primary 5% cutoff require fewer or equal false calls and at least as many signed hits as the common and full controls for both speed regimes in both zones. Also require lower lower-layer anomaly RMS, including the high image-weight subset, and no increase in penalized turn errors in either direction. Retain 2% and 10% for sensitivity. Require a stable change between four and eight substeps, no larger than the full carrier's RMS change. Reject any recorded normalized mass, momentum, vertical-boundary, top or net transport energy defect exceeding 1e−10, mean defect above 1e−12 m/s or accepted stage crossing fraction above 0.8 plus roundoff. Confirm stationary input, axis swap within 1e−12 m/s and the original donor controls. These are measured-mean reconstructions. No operational change.

## Results

In the near wake at eight substeps the slow trial gave 0.6794 mm/s RMS error at a common speed and 0.6461 with fully varying speeds. Keeping one, two or four vertical patterns gave 0.6405, 0.6365 and 0.6456 mm/s.

In the fast trial those five errors were 3.4523, 4.2073, 4.3846, 4.0968 and 4.2100 mm/s. Two patterns beat full variation in the high image-weight subset, 3.3342 against 3.5781 mm/s. Common speed still led at 3.1779. Farther away the corresponding errors were 2.2213, 2.3231 and 2.1421 mm/s.

Of 9,138 opposing observations near the island in fast water, two patterns found 4,645 with 25,068 false calls. Full variation found 4,274 with 24,702 false calls. A common speed found 2,666 with 12,417 false calls. The two turn penalties for two patterns were 7.29 and 5.06 seconds against 7.19 and 5.26 for full variation.

## Physics

The direction of the flow that carries momentum matters. Filtering out narrow vertical variations still leaves enough shear to drive frequent returns.

## Prediction

Results depend on speed and distance from the island. The two-pattern solution missed the joint accuracy and warning requirements.

## Decision

Reject a fixed number of carrier modes as a remedy. Keep full measured profiles for scoring.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-carrier-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-carrier-20261229.json)
