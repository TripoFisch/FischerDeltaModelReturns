# Can sediment travel after it first settles?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-mobile-bed-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Moving fresh deposits between reaches conserved sediment but lost the small improvement from leaving them in place.

## Question

Would a moving reservoir of freshly settled grains restore peaks beyond one local reach while keeping the full mass budget?

## Method

Add temporary bed transport before slumping to the active bed. Restrict every cell face and junction crossing to recipients with consistent water direction.

## Measured

Check local and global mass, timestep refinement, optical events, paired observations and broader forecast controls.

## Results

The initial receiver calculation failed the transfer identity. A synthetic 1-to-2 branch exposed the problem with archived single-precision flow. A 400 kg transfer arrived as 400.000012 kg. Promoting the receiver normalization to double precision restored balance without changing tolerances.

All 24 final replays closed within four parts per billion. The ordinary and stationary control fields matched their earlier digests on all three dates. Doubling sweeps changed the largest individual concentration by less than 0.0073 mg/L and the regional errors by less than 0.01%.

Sustained Old River errors were 25.442 and 28.096 mg/L with connected transport, versus 25.375 and 28.084 without movement of the delayed material.

## Physics

Gross movement in and out of Old River during the November runs was around 38 and 34 tonnes each way. The two directions nearly canceled. Net additional material was only about 73 and 5 kg respectively.

## Prediction

A stationary delay gave 6.165 mg/L regional root mean square error. Movement within each channel gave 6.178, movement across channels 6.186 and movement only above the erosion threshold 6.188. Every motion case failed six station-period safeguards.

## Decision

Keep mobile-layer transport out of the issued model. Retain the higher precision calculation as a verified requirement for this research experiment.

## Limitations

Archived boundary and flow records can include later revisions. Optical estimates are indirect. Three reused development windows do not establish live forecast accuracy.

Moving grains at friction speed is a hypothetical scale. The data do not provide a measured near-bed transport velocity, and repeated crossings contribute more than once to gross quantities.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 16:53 UTC.
- 2026-12-30 · Closed at 17:05 UTC. Keep mobile-layer transport out of the issued model. Retain the higher precision calculation as a verified requirement for this research experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-mobile-bed-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-mobile-bed-20261230.json)
