# Does the order of USGS sections change the fitted channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-simultaneous-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The adapter lost one arm of every paired flood measurement in the test. Reversing the same public records changed the fitted width at 1,000 m³/s from 111 to 528 m.

## Question

When an overflow channel is measured at the same time as the main bridge, what actually reaches storage and how much flow is lost?

## Method

Repeat the same Woodland measurements in source and reversed order. Compare station totals, area times velocity and composite width to both orderings. Preserve same-day revisits.

## Measured

Check field time and identifiers, area, velocity, flow, component losses, unit conversion and resistance to malformed, repeated or unrelated rows.

## Results

Replaying 76 sections through the current adapter produced 69 stored times. Last-write replacement changed seven measurements when the response order was reversed. Flow shortfalls ranged from 13.89% to 86.11% across the two orders.

Checked sums from the seven pairs agreed with the separate USGS station totals within 0.19%. Three repeat sweeps on separate visit times stayed distinct. Ninety-one invalid or ambiguous scenarios were rejected in the diagnostic.

At 1,500 m³/s fitting the checked sums with the existing formula predicted 9,041 m width, far beyond the approximately 2,300 m measured there.

## Physics

A timestamp alone does not identify a complete section. The aggregation error precedes the hydraulic fit.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Preserve component identity in future ingestion work. Withhold both raw last-row use and unbounded refitting as model recommendations. No shared code was edited.

## Limitations

The local name check is a diagnostic and does not generalize to unknown branches. Matching offsets were reported for only three of seven pairs. Added width is a proxy.

These are fresh offline databases and a specific source response order. Existing stored data were not changed or inspected.

## Reproduction

Follow README.md in tools/validation/delta_flood_onset_20261230. Fetch the channel and visit records, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all nine result files.

## Record history

- 2026-12-30 · Registered after observing seven timestamps with paired component names and inspecting the storage key. The actual database and order-change outcomes remain untested.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 91 ambiguity, 650 geometry and 70 split checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-simultaneous-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-simultaneous-20261230.json)
