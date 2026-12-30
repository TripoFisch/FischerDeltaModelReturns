# Can a storage check keep a local flow clock physically consistent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-storage-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Restoring detailed records when storage or branch shares drifted kept every flow direction with about 56% of the original active flow values.

## Question

Can a storage check keep a local flow clock physically consistent?

## Method

Restore finer records at both ends when timing distorts channel storage. Also test for changes in how a junction divides the water.

## Measured

Compare the water passing each connection and the amount stored against the known five-minute calculations.

## Results

With a 0.1% storage limit and a one percentage point limit on outgoing shares, the method kept 56.21%, 56.75% and 56.15% of the active water numbers.

All three starts preserved gross and net volume to numerical precision. No wet store became dry and no peak junction mismatch rose above its original maximum.

Individual junction residuals could change by up to 0.002 cubic metres per second. Tightening the storage limit tenfold took roughly 91% of active values.

## Physics

A current can turn around between two reports. An average can preserve net volume while losing a trip in each direction.

## Prediction

No field forecast is being scored.

## Decision

Keep shared timing with both checks for a storage and playback prototype. Require actual serialization, runtime, closure and parcel routing checks before changing any public data.

## Limitations

The test uses the complete calculated water history. The counts are not compressed file sizes, and a flow share is not a measured particle trajectory.

The reference is the five-minute hydraulic calculation on three development starts. There is no independent forecast comparison.

## Reproduction

Run the standard library checks on saved evidence or repeat all three replays with the verified input histories.

## Record history

- 2026-12-30 · Registered before comparing water clocks.
- 2026-12-30 · Keep shared timing with both checks for a storage and playback prototype. Require actual serialization, runtime, closure and parcel routing checks before changing any public data.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-storage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-clock-storage-20261230.json)
