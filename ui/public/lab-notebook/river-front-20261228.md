# Does separating the tide improve the Delta starting state?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-front-20261228.html) · Delta salinity · 2026-12-28 · completed

A better estimate of the recent trend helped the fallback only.

## Question

Can the Morgan City trend method identify a moving salt front in the river?

## Method

Transfer only the estimator. Use 72 hours ending at issue, with hourly minimum support for a line plus 24 h and 12.4206 h harmonics on the available paired station minus model anomalies. Clip the latest level to prior residual extremes. Keep the original safety checks, gains, tapers and missing-gauge rules of the paired Old and Middle River correction. Separately try the same level on the two independent stations from salt-corridor when the pair is unavailable. No trend extrapolation.

## Measured

Require lower median full RMSE and MAE and week-two RMSE with a majority of full improvements on activated starts at both targets. Require the same inputs, clocks and water, finite nonnegative tracer and a relative budget residual below one part per million. Score all 43 sites including the eight excluded gauges at matched quarter hours with at least 24 readings. Report RMSE, MAE and bias on the full run, weeks and shorter bands from the earlier study including day 14. Holding uses a reading within six hours of issue. Reject any change with a supported RMSE loss over 5% on any of the seven bands, fewer wins against holding in a band on all or excluded gauges, or worse mean or median paired percentage RMSE across all or excluded sites on full or week two. Do not tune on outcomes. Check joint effects separately before retention.

## Results

The 72-hour estimate at the primary pair did not pass. On the backup route it lowered full-network mean RMSE by 1.025%, compared with 0.996% for the shorter method.

Both fallback methods had 96 wins in 231 comparisons to holding. The trend update failed a later stress test.

## Physics

An ending level can track an advancing front. Removing tidal frequencies does not establish the cause of that front.

## Prediction

The nominal gain is small relative to sensitivity to the instruments.

## Decision

Carry the fallback to the same instrument tests. Reject the trend on the primary pair.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

These are 72 hours of readings by observation time. Actual operational delivery is not established.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Carry the fallback to the same instrument tests. Reject the trend on the primary pair.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-front-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-front-20261228.json)
