# Can ordered water inside a reach improve the tide without moving the error elsewhere?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-moving-slugs-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Remembering the order of water in the Antioch reach improved all six starts there and moved errors downstream.

## Question

Does a two-part moving water column keep the salt front sharper than a single donor mean?

## Method

At the same four reaches keep a leading and trailing equal-volume bin per model cell, withdraw the true donor end before junction mixing and remap to the two halves in physical order after each substep. Keep the existing exchange flow and conserve tracer. Compare with flattening each substep, the same method only at the persistent weak reach 51 and distributed memory. This is an independent finite-volume analogue of parcel transport. Reject invalid volume, negative tracer or branch overlap.

## Measured

Use the same local and whole-domain rules as delta-local-switch. Require paired subcell mass closure to 1e-8 relative or better. Extra physics must improve against the single-bin control as well as the original reference. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The Antioch-only run increased historical wins against QUAL from 14 to 17. Its median Antioch RMSE fell 0.80%, but Dutch Slough error rose 7.99% on the November 2 start.

Spreading ordered transport across all four reaches reduced the count to 15 and raised whole-window mean relative error 0.71%. The flattened control was worse still.

## Physics

Two ordered inventories can carry a front without changing the total mass. They also alter the salinity seen by adjoining reaches.

## Prediction

Neither the four-reach change nor the local change passed the full network safeguards.

## Decision

Reject both for deployment. Keep the same-reach control and check dispersion separately.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both for deployment. Keep the same-reach control and check dispersion separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-moving-slugs-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-moving-slugs-20261228.json)
