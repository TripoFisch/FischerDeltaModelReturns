# Can a salt profile tell us where to sample inside a channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rotterdam-transfer-20261228.html) · Delta salinity · 2026-12-28 · completed

A continuous salt profile slightly reduced deep error but delayed some Rotterdam peaks.

## Question

Does preserving layer averages while reconstructing the local sensor value improve the Dutch wedge?

## Method

Replay Lekhaven aug25, jan25, pia, oct, autumn and feb22nl in scorecard_20261225/eighteenth/evidence. Use the observed upper, middle and lower levels and fixed tide windows. Reconstruct the three cell means in cumulative wet area with a monotonized central minmod slope, factor two, bounded faces and constant exterior cells. Preserve each cell inventory. Keep original sampling if any layer is at most 1 mm. Score matched depths and deep minus upper differences, principal lunar tide and deep peaks.

## Measured

Require lower pooled deep RMSE and peak MAE, no worse peak timing or absolute peak bias, no over 5% RMSE loss at any depth or contrast in any period. Reject failures before transfer.

## Results

Across six periods, lower RMSE fell from 492.37 to 492.17 mg/L. Peak timing MAE increased from 83.42 to 83.56 minutes over 73 events.

## Physics

Reconstruction preserves layer inventories but cannot add missing salt.

## Prediction

Timing missed the stated requirement.

## Decision

Do not transfer the static profile. Test short-lived entrainment and a sharp front separately.

## Limitations

Data are development replays. Use no future information for corrections. Preserve earlier hidden windows. Leave operational forecasts alone. A pass qualifies a method for a separate Bay experiment only. Never transplant fitted coefficients or claim issued forecast skill.

The timing difference amounts to one ten-minute interval across the events.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Do not transfer the static profile. Test short-lived entrainment and a sharp front separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rotterdam-transfer-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rotterdam-transfer-20261228.json)
