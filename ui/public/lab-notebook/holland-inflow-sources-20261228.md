# Which waterways deliver the excess conductivity to Holland Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/holland-inflow-sources-20261228.html) · Delta salinity · 2026-12-28 · completed

Junction 102 consistently supplied excess conductivity to Holland Cut. The largest contribution in September and October came from outside the named channel flows.

## Question

Three starts already have more than half their same-clock Bacon error at Holland. Does high conductivity arrive at the junction 102 end of 117, return from junction 99, or both? Which adjoining channels supply excess during entry into 117? Check the parallel route to 114 at 98 as context.

## Method

Observe the same four frozen Sturgeon controls as the gradient study. Trace actual substep inflow, donor conductivity, return and simultaneous mixed transfer from every neighbor of 102 and 99 into 117 and from 98 into 114. Keep any non-channel remainder separate. Compare inflows with the observed mean at Holland in the corresponding 25-hour block. For every contributor report gross volume and signed gross excess routed to the target. Also report signed net excess and the paired exchange term at both ends of 117. Run a 12.5 and 50 hour sensitivity. Exclude unsupported blocks from excess sums, count support and retain raw loads.

## Measured

Reject attribution if rerunning changes any of ten recorded predictions, the hydraulic input, tracer budget or the previously sampled 117 gauge. Require the donor shares and non-channel remainder to reproduce the entire target inflow volume and conductivity load within 1e-9 relative to gross totals or 1e-5 absolute. Require the same positive leading named donor on all three groupings within a start. Keep a common priority only if at least three of four starts agree on the leading donor at the same end and that end is a net importer of excess. No coefficient change, station overwrite or promotion. Disclose any unsupported mixing assumption.

## Results

At 102, the additional input supplied 44.1 to 53.9 m³/s of gross inflow to 117. Channel 121 led on the November starts. No single named channel at 102 met the three-start criterion.

At 99 the net excess left 117 despite a large return from 115. At 98 the separate 116 to 114 path met the three-start rule in October and November.

## Physics

The mixed junction reproduces gross loads and volumes. Separating storage from external inputs is necessary to identify the remaining term.

## Prediction

All ten original station series, Holland and the tracer residuals matched the preceding replays. No new forecast.

## Decision

Resolve the opening at 102 and retain the 116 to 114 route for further checks. Keep the solver unchanged.

## Limitations

Use September 3, October 3, November 2 and November 19, 2026 replays from the gradient experiment. Lock the same provisional data and issue times. Match the registered gradient hashes. Holland is one point within the reach. Gross donor shares include recirculation and cannot establish the unique origin of salt. Mixed transfers are valid only at fully mixed junctions. No observations are fed into the trajectories after issue. Three windows have observed boundary forcing. No protected archive, production or DSM2 forecast comparison.

Grouping by tide cannot uniquely identify a parcel or a remote source.

## Reproduction

Run python sources.py --check in tools/validation/bay_exchange_20261228. See sources.md for the full setup.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the local compute server after the 2.1.3 checkpoint. Resolve the opening at 102 and retain the 116 to 114 route for further checks. Keep the solver unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/holland-inflow-sources-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/holland-inflow-sources-20261228.json)
