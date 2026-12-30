# Are longer tracks reproducible when the water records keep their precision?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-repeat-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Fixing daily rounding confirmed the improvement in average travel but did not settle the choice of a tidal reconstruction.

## Question

Are longer tracks reproducible when the water records keep their precision?

## Method

Rerun the full comparisons with single precision for channel area and external supplies and withdrawals.

## Measured

Compare five-minute solver output with reduced time histories on three previously checked development starts.

## Results

With all six original seeds at hour thirteen, the average distribution difference by channel tenth was 24.44% for quarter samples, 19.60% for the straight reconstruction and 19.50% for the curved one.

The curved version met the movement limits in six groups and the straight version in four. Only five groups for each method retained the squared-distance advantage through every seed omission.

## Physics

A reversal can send water back toward a different branch. The branches need consistent flows and a shared clock to carry water through a junction.

## Prediction

No field forecast skill is inferred.

## Decision

Keep the precision repair separate from the timing proposal. Test the latter with new random draws.

## Limitations

The reference is solver transport. Corrected records can change the order of random branch choices even when the total flow changes very little.

This tests numerical consistency. Forecast improvement remains unverified.

## Reproduction

Follow the methods to check the summaries or repeat the encoded transfers and native releases using the three verified water histories.

## Record history

- 2026-12-30 · Registered before inspecting the comparisons.
- 2026-12-30 · Keep the precision repair separate from the timing proposal. Test the latter with new random draws.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-repeat-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-repeat-20261230.json)
