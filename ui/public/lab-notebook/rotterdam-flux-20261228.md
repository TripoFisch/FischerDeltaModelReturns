# Does entrained water retain a vertical signature at Rotterdam?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rotterdam-flux-20261228.html) · Delta salinity · 2026-12-28 · completed

Temporary interface memory did not improve deep chloride error at Rotterdam.

## Question

Can temporary memory of the moving layer interface recover a passing salt front?

## Method

Map previous layer boundaries by wet area. Assign newly submerged strips a one-step donor anomaly. Remove its layer mean and limit uniformly to local extrema. Keep each current inventory exactly, with no change on thin layers, absent cores or missing history.

## Measured

Repeat all six periods, three sensor checks and identical error, peak, timing and adverse-site criteria from rotterdam-transfer.

## Results

Lower RMSE went from 492.37 to 492.71 mg/L and peak timing MAE from 83.42 to 83.84 minutes.

## Physics

Inventory-balanced entrainment alone cannot resolve this bias.

## Prediction

Peak magnitude improved slightly while timing and deep RMSE worsened.

## Decision

Reject the moving-strip sensor reconstruction.

## Limitations

Kinematic sensor test. A moving interface can also result from horizontal transport.

A layer fraction can move through horizontal transport too.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject the moving-strip sensor reconstruction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rotterdam-flux-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rotterdam-flux-20261228.json)
