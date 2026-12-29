# Does separating False River from Old River improve salt predictions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/franks-salt-partition-20261228.html) · Delta salinity · 2026-12-28 · completed

Two salt inventories reduced error at Holland Cut and Bacon Island in all four initial periods.

## Question

Each opening currently returns one shared concentration. Does a conservative two-part storage model reduce the downstream excess without losing accuracy elsewhere?

## Method

Freeze the measured west fraction at +1 m NAVD88 from sectors.json (38bb9236) before release of scores. Split only tracer storage, keeping both initial concentrations equal. For each transport substep transfer the western excess of net water over its volume share east, or reverse when negative, at donor concentration. The primary case adds no recirculation. Test the 0 m geometry separately and an equal-volume return loop of the absolute inter-sector transfer each way at +1 m as sensitivity bounds. A neutral case must remix each substep. No coefficient selection. Use the seven-opening control, transfer hashes in the preceding audit and the four existing truth archives beginning 1da7e717, 4c105883, 119e1982 and 666b3941. Collect exact 15-minute matches at all 43 available sites including False River and Dutch Slough, flagging any assimilated or boundary sites as context.

## Measured

Stop on changed water or times, nonfinite or negative tracer, overdrawing a side, relative overall budget above 1e-6, pool residual above 1e-7, or neutral error above 1e-5. Compare RMSE, mean absolute error and bias with control and the last reading within six hours before issue. Report up to 336 hours, days 1-2, 3-5, 6-10, 11-14 and the last day separately with at least 24 matches. Advance to independent testing only if both Holland and Bacon improve full-period RMSE and absolute error on at least three starts each, their week-two RMSE improves on at least three starts each, and no supported full-period site loses over 5% in RMSE. Look for the same direction at the two target sites in both sensitivities. Show losses to persistence. No production selection from these known dates.

## Results

Bacon Island RMSE fell from 44.63 to 32.89, 192.55 to 160.43, 123.73 to 106.67 and 171.21 to 157.55 µS/cm. Only the September result beat holding the last reading there.

Holland Cut and Bacon Island both improved in mean absolute error and week-two RMSE on four starts. False River and Dutch Slough RMSE rose on every start. None of the full-period regressions exceeded 5%.

The lower level and added recirculation yielded the same direction at the two target sites. Complete remixing reproduced the original trajectories.

## Physics

Two volumes preserve the measured geometry weights. Transfers follow the signed water balance. Recirculation and a sharp division are sensitivity assumptions.

## Prediction

Passed the development screen. No independent forecast result.

## Decision

Test the fixed split on August 19 and October 18. Keep the operating model unchanged.

## Limitations

Use only the existing four 2026 development replays starting September 3, October 3, November 2 and November 19. Observe the original restart and issue cutoffs. The first three use historical boundary forcing. November 19 stops after 332 hours with sparse Bacon samples. No later gauge assimilation, protected holdout, new forecast, production change or matched DSM2 conductivity forecast. Freeze the control and station receipts in bay_exchange_20261228/inputs.json and gradient-inputs.json, including their upstream water checks. Record further data hashes before scoring. Station errors use measured conductivity in microSiemens per centimetre.

The initial station set includes Highway 4 and Victoria Canal. Other regional starts are excluded from this control. See the separate western restart study.

## Reproduction

Follow reproduce.md in tools/validation/bay_franks_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Test the fixed split on August 19 and October 18. Keep the operating model unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/franks-salt-partition-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/franks-salt-partition-20261228.json)
