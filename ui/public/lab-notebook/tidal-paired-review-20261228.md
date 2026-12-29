# Can a bank estimate and a more cautious restart work together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-paired-review-20261228.html) · Delta salinity · 2026-12-28 · completed

The small Emmaton bank contrast survived an independent rerun of the cautious restart.

## Question

Do the effects survive a simultaneous rerun and a gate based on station uncertainty?

## Method

Use the margin rule as a provisional candidate with the previously preferred physically finite bend response and grouped ports. Rerun the restart alone and require exact station agreement. Separately run the grouped bank and section on that same initial condition. Add only their simultaneous bank minus section difference to the new unpartitioned Emmaton prediction. No other site gets a bank adjustment and no flux is fed back. Keep the New York flow diagnostic separate.

## Measured

Require the margin rule to pass delta-uncertain-start and every broad gate on the combination. Require lower whole MAE and RMSE, lower median tidal amplitude and absolute timing error at Emmaton relative to that restart, and at least four bank gains still identifiable under the 3 percent comparison envelope. Treat a passed bank effect as a diagnostic until depth and position are verified. If it fails, separate it from any standalone starting-state decision. Require the same inputs, clocks and water, finite nonnegative tracer and a relative budget residual below one part per million. Score all 43 sites including the eight excluded gauges at matched quarter hours with at least 24 readings. Report RMSE, MAE and bias on the full run, weeks and shorter bands from the earlier study including day 14. Holding uses a reading within six hours of issue. Reject any change with a supported RMSE loss over 5% on any of the seven bands, fewer wins against holding in a band on all or excluded gauges, or worse mean or median paired percentage RMSE across all or excluded sites on full or week two. Do not tune on outcomes. Check joint effects separately before retention.

## Results

The restart reproduced exactly. A simultaneous bank-versus-section estimate cut median Emmaton RMSE by 0.105% and MAE by 0.036%. All six changes retained their sign under the 3% verification envelope.

Median absolute M2 timing error changed from 1.615 to 1.609 hours. The joint network gain was 0.761% versus 0.759% for the restart alone.

## Physics

Grouping common ports restores the neutral solution. Only a contrast within the same run is added to the station estimate.

## Prediction

The gain is small relative to the unresolved tidal signal.

## Decision

Keep the bank contrast as a separate local diagnostic pending verified sampling depth. Retain the standalone guarded restart.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

This comparison cannot establish field accuracy at a tenth of a percent.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Keep the bank contrast as a separate local diagnostic pending verified sampling depth. Retain the standalone guarded restart.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-paired-review-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-paired-review-20261228.json)
