# Can the daily expansion of the wet banks change which way Turner Cut flows?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-pressure-banks-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Adding flooded area on the river and on the inland branch had opposite effects. Changing both erased the apparent gain.

## Question

Can the daily expansion of the wet banks change which way Turner Cut flows?

## Method

Allocate connected terrain cells only once. Integrate their storage contribution through each flood and ebb before solving for the new current.

## Measured

Compare paired discharge, direction, tidal timing and centered stage on the seven open development replays.

## Results

At the 300 metre limit, changing landward storage alone raised root mean square error from 43.33 to 43.96 cubic metres per second. Changing the four river reaches alone lowered it to 42.75. Changing all seven gave 43.37.

The island fork showed the same contrast, from 40.92 to 41.51 inland, 40.38 on the river and 40.96 together. The 600 metre results were within 0.01 of those errors.

The peak free junction imbalance across the tests was below 5.1e-14 cubic metres per second. No storage case resolved the early rising current.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Do not select only the four reaches that helped. Seek independent evidence on which banks store moving water.

## Limitations

Connected terrain follows stage reversibly. This approximation cannot represent an impounded area or independently operated opening.

This diagnostic uses reconstructed inputs. It does not measure forecast performance.

## Reproduction

Follow the methods to check the summaries or repeat the network response using the seven verified development histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Do not select only the four reaches that helped. Seek independent evidence on which banks store moving water.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-pressure-banks-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-pressure-banks-20261230.json)
