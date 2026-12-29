# Do the extra lines drawn to junctions steal physical channel length?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-chainage-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

On channel 442, using the map fraction for transport would drop nearly a kilometre of physical waterway.

## Question

When we restore a physical waterway, can we also keep the correct distance for transporting salt?

## Method

Channel 442 has 2,918.46 m of hydraulic length but 4,616.5 m of compiled map line. The extensions bridge from DWR’s traced centerline to network junction coordinates. A one-to-one rendering fraction applied to water and tracer transport could allocate too little of the physical length to this channel even if every pixel is covered correctly. This experiment is independent of acceptance of any child contacts.

Compare the exact compiled transition fractions, projections onto the original DWR axis and an alternative that first removes endpoint extensions using the independently recorded lengths. Use the original axis as a length audit, not bathymetric truth. Classify straight versus distorted chains by ordering, nearest centerline disagreement and the fraction of the calibrated length lost. Retain a negative control on undistorted artificial lines and positive controls with one or both ends extended. Evaluate the original and full Bay grids and the protected sleeve. Report the resulting head-to-tail constituent gradient distortion and travel time at a transparent 0.5 m/s. Use all eligible island branches from the prior study and evaluate ordinary single cuts for scale, leaving their existing delivery unchanged.

Evaluate a split that interpolates the physical parent coordinate separately from the displayed chain. Clamp projections outside the source extent to the corresponding channel end. Check that the map can be sampled in both directions within the retained portion, with all new cuts on positive-length tracked sides, correct flow sign and no extra external node. If a new cut reaches an endpoint, keep the missing length visible. Do not manufacture a hydraulic reach under either approach.

## Measured

Require ordered projection and positive physical length. For a proposed correction require agreement of endpoint-trimmed and independently projected fraction widths to within one 60 m source pixel or 2% of the reference branch length, whichever is larger. Fail closed on inconsistent branches, and preserve the original cuts and junctions. No skill claim follows from a time-of-flight illustration.

## Results

The mapped line includes 882 m and 815 m endpoint links, for 4,617 m total. Its hydraulic length is 2,918.46 m.

Applying the rendered fraction directly to transport would leave 1,931 m on the original grid. Projecting to the DWR line and independently removing the added connectors both give 2,918 m.

At a constant illustrative 0.5 m/s, that translates to 64 versus 97 minutes. All three retained routes pass the separate coordinate checks.

## Physics

Explicit map-to-transport coordinates preserve the source physical length without assigning a channel to a drawn link.

## Prediction

No measured velocity or tracer passage time was used. The travel comparison is illustrative.

## Decision

Keep map fraction and hydraulic distance separate in future coupling tests. Preserve existing single-cut sites.

## Limitations

The original DWR axis contains its own simplifications. Both cartographic extent and simulated hydraulic length must be confirmed before changing advection, volume or calibration.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep map fraction and hydraulic distance separate in future coupling tests. Preserve existing single-cut sites.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-chainage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-chainage-20261229.json)
