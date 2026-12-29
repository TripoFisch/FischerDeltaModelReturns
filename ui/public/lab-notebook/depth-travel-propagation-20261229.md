# Can the stronger lower-gauge result carry across the tidal network?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-propagation-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Directly copying a saltier neighbor’s offset inland worsened the network error. Restricting a lasting level adjustment to the saline end was more promising.

## Question

Is a delayed change from the more saline end a better way to move a salt supply correction inland than applying a persistent correction at each gauge?

## Method

Construct shortest hydraulic paths between the 43 nominal sensors using the supplied graph and published fractional positions. Verify lengths against available matched network distances. If the full geometry is unavailable use only the previously established path distances. Verify the earlier Port Chicago and Collinsville path labels. Inspect support where published channels do not overlap the measured axes. Do not add any links.

Measure earlier 25-hour concentration, the corresponding model level offset and the closing full-week tendency. Allow a donor only where the prior mean exceeds the receiver by at least the opposing three-percent calibration variation and by 5 µS/cm. Among feasible donors take the nearest connected sensor and bound the imported adjustment by both travel and dilution. Include a companion reversing the concentration direction and a no-travel version. Also test a retained offset only at the more saline end, combining it with the equally blended harmonics. Keep original observations and targets fixed.

For each link compute propagation delay using a two-layer internal wave with density contrast from the lower-probe conversion. Use the earlier 5 and 10 m depth scenarios if measured bed depth is unavailable. Compare tidal travel at the equivalent positive mean from the earlier Bay Point flow, approximated by 0.25 m/s. At a sloping front the same displacement can cause a larger concentration change where tidal variance is larger. Compare direct concentration transfer and an adjustment scaled by the receiver-to-source ratio of historical tidal amplitude. Keep both hypotheses bounded and include a version excluding the eight uncertain sites as donors.

## Measured

Report which donors enter, path and travel times, 14-day paired errors and early/late leads with counts and five-percent losses. Compare to the earlier half harmonic adjustment, Port constant offset and stronger regional alternatives. Require agreement of both DSM2 and non-DSM2 sites for a general claim. Include isolated negative outcomes and any clipping.

## Results

A graph reconstructed from the historical channel table matched 129 earlier hydraulic distances to better than a millimetre. Port Chicago to Mallard spans 8.86 km on channels 438, 443 and 437. Mallard to Collinsville spans 6.96 km via 437, 291, 290 and 436. The initial reader stopped on an absent bed field. The revised graph explicitly identifies unavailable depths.

The half harmonic response alone scored 363 µS/cm regionally. Propagating offsets at the density-wave delay gave 375, tidal travel gave 375, amplitude scaling gave 373, and adding the earlier trend gave 405. A reversed donor direction gave 372. Removing eight flagged donors gave 374.

Retaining a variance-weighted offset at the saline end improved the whole region to 344 with 20 of 21 wins against QUAL. Outside the eight flagged locations it edged upward from 278.6 to 278.8. The stricter matched group stayed at 507.

## Physics

Network distance constrains plausible travel. The same absolute concentration offset does not move intact through branches and mixing zones.

## Prediction

Most of the gain came from the saline end. Direct propagation did not transfer consistently.

## Decision

Keep the saline boundary idea. Test local flushing rather than importing the neighbor’s error.

## Limitations

A shortest path can be blocked by controls or junction flow division. No measured postlaunch flow is assumed. Concentration differences here are between stations that need not share sensor depth. This is a statistical diagnostic informed by physics, not a flux sent around the channel network.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the saline boundary idea. Test local flushing rather than importing the neighbor’s error.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-propagation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-travel-propagation-20261229.json)
