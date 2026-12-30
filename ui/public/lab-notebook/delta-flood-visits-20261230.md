# Can simultaneous USGS surveys survive a refresh?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-visits-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The old reader kept one arm of each simultaneous survey. The replacement preserved all 76 manufactured sections in all 72 trials and flagged seven ambiguous times for review.

## Question

Can we preserve each signed channel observation and link it to its field visit without inventing a combined section?

## Method

Use the earlier Woodland observation pattern to construct 76 test sections at 69 times across 66 visits. Invent values, times and positions for this test, including two negative flows. Run the archived USGS reader and the revised reader against in-memory responses.

Cross twelve orders with combined and separate fetches, a fresh store and two differently ordered older calibrations. Duplicate the last response in reverse. Test database reopening, same-time surveys, revised and missing values, invalid units, conflicting field links and interrupted updates separately.

## Measured

Compare signed measurements, location offsets, feature and visit links, retained calibration rows and flagged clocks. Check that corrections change only their own section and that failed batches leave no partial update.

## Results

Reversing the same manufactured responses changed seven of 69 calibration rows under the earlier reader. All 72 revised imports produced the same ordered set of 76 components. The two opposing flows retained their signs.

A fresh store admitted 62 unambiguous calibration rows. Each upgraded baseline kept its own 69 original rows, with the seven ambiguous times exposed separately. When another arm appeared on a later fetch, the first section stopped acting as the whole river.

All 26 focused tests and 89 adjacent regression tests passed locally. One live network test was excluded. The offline replay reproduced the same component digest after the final checks.

## Physics

One gauge can have simultaneous measurements in distinct channels. Preserving their signed flows, positions and field links supports later hydraulic checks. This test cannot establish channel connectivity or a reversal mechanism.

## Prediction

No model was fitted and no forecast or competing model was scored.

## Decision

Retain the reader and additive storage repair locally. Keep the earlier calibration at ambiguous times on upgrade and expose those times for review. Reject automatic summation. No deployment or change to the fit algorithm.

## Limitations

These are synthetic data-integrity checks. No new field archive or held verification period was opened. The earlier field work found close agreement for many discharge sums but did not establish additive geometry.

The historic time-only choice can differ between upgraded stores. A fresh calibration may have fewer samples. Those effects on fitted cross sections must be measured independently. No deleted historical section can be recovered until the provider supplies it again.

An absent feature is not treated as a retraction. Revision history covers the stored attributes, with provider timestamps resolved to microseconds. An unlinked field visit remains unlinked. No station total, stage or quality flag is inferred.

## Reproduction

Follow tools/validation/delta_flood_visits_20261230/README.md. The offline replay checks the earlier reader digest and records the current reader, store, test and replay hashes. Run the listed Python tests with the live test excluded.

## Record history

- 2026-12-30 · Registered after reviewing the Woodland and previous survey-visits reports and before running fresh storage tests.
- 2026-12-30 · Archived the nine earlier reader references before editing. Replayed 72 orders and upgrade cases, checked migration and fault handling, and retained the local data repair after the offline tests passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-visits-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-visits-20261230.json)
