# Can the pressure response and the earlier plume direction work together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-paired-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The 100 m pressure response and the earlier plume direction improve five-site sediment error together. The change is very small and holding the last reading remains better at Holland.

## Question

With the more conservative 100 m footprint, does using pressure and momentum together clear both earlier station comparisons?

## Method

Keep the original registered screens. Run the 100 m terrain pressure response and the mapped deep 100 m direction rule simultaneously in all three sediment replays. Compare with both single changes and the original.

## Measured

Use all 17,745 matched quarter-hour optical readings from October 18, November 2 and November 19, 2026. Compare with the original model, the previous depth-weighted route and holding the last Holland reading.

Require lower absolute, root mean square and centered squared errors at Holland on each date. Require both five-site averages to fall for each week and overall, and both averages to fall at the other four sites combined. Veto any station-period loss above one percent.

## Results

The five-station average RMSE falls from 6.261362 to 6.259964 estimated mg/L. Directions alone reach 6.260429 and the pressure change alone reaches 6.260826.

Both errors improve at 12 of 14 station-periods against every reference. The largest penalty relative to the original is 0.00237% for Old River RMSE on November 2.

Holland RMSE falls from 1.79536, 3.77034 and 3.12073 to 1.79102, 3.76300 and 3.11277. Holding the last reading gives 0.55636, 0.82277 and 0.50626.

## Physics

The shared opening response passes the internal flow checks. The independently estimated direction rule settles the reservoir load on every transport substep. Relative sediment residuals stay below 4e-9.

## Prediction

All three registered internal comparisons pass. These improvements are much smaller than the uncertainty in suspended sediment inferred from an optical sensor.

## Decision

Keep this as the next experimental control. Test on independent periods and verify the opening geometry before considering a default change.

## Limitations

Only the local loop responds. The rest of the network imposes water and stages. Turbidity is an optical proxy for suspended sediment and field records are sparse at Old River.

## Reproduction

Follow the hydraulic and sediment replay instructions in the study.

## Record history

- 2026-12-30 · The pressure test helped against the original but lost against the existing steering rule. Registered their combination before evaluating it. Use the smaller of the two hydraulically eligible widths to limit uncertain margin volume.
- 2026-12-30 · Three more network replays completed with all existing samples, all hydraulic and sediment screens and the two individual mechanisms as controls.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-paired-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-franks-paired-20261230.json)
