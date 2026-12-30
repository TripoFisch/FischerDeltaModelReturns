# Does checking each junction protect the tide through a fast turn?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-route-balance-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Restoring the whole junction when its flow balance shifts kept every tested direction and passed the remaining water and size checks.

## Question

Does checking each junction protect the tide through a fast turn?

## Method

Test an explicit limit on the change in local flow balance, with straight and curved changes in current. Recheck direction, storage, file cost and parcel motion.

## Measured

Compare five-minute solver output with reduced time histories on three previously checked development starts.

## Results

Both straight and curved reconstructions passed the local balance, direction, storage, split and byte requirements on all three starts. Neither produced a sign disagreement. The maximum aggregate passage discrepancy was below 0.018 parts per million of gross passage.

The straight version required 48.34 to 48.71% of the full transfer bytes. The curved one required 48.25 to 48.55%. Endpoint distribution differences in tenths of channels averaged 1.315% and 1.388%, respectively, against 7.940% for sampled water.

Both improved mean channel and position distributions in all six groups. For the straight version, the mean difference in mass gone was 0.048 percentage points and the largest individual difference was 0.181.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Take the simpler straight reconstruction with the local check into a longer test. Keep the curved alternative as a control. No public format changes.

## Limitations

This is a second experiment using the same development histories. It does not establish an advantage on independent tides, wet floodplains or real tracks.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to check the summaries or repeat the encoded transfers and native releases using the three verified water histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Take the simpler straight reconstruction with the local check into a longer test. Keep the curved alternative as a control. No public format changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-route-balance-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-route-balance-20261230.json)
