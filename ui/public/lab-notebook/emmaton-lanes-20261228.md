# Does the left bank experience a different tide at Emmaton?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-lanes-20261228.html) · Delta salinity · 2026-12-28 · completed

The first Emmaton split changed other channels before any bend motion was enabled.

## Question

Does cross-sectional averaging obscure a shallow-bank tide at the actual meter?

## Method

Use the prior three-strip two-layer model at the mapped channel distance with DWR sections. Verify a neutral partition. Compare a bend-memory model sampled as a whole section and on the left bank. Independently test immediate bend response without lag. Depth average each bank because intake depth is uncertain. Compare each to the same section control.

## Measured

Require a majority of full Emmaton RMSE gains, improved median MAE, lower absolute tidal amplitude and timing errors on supported fits. Require the same inputs, clocks and water, finite nonnegative tracer and a relative budget residual below one part per million. Score all 43 sites including the eight excluded gauges at matched quarter hours with at least 24 readings. Report RMSE, MAE and bias on the full run, weeks and shorter bands from the earlier study including day 14. Holding uses a reading within six hours of issue. Reject any change with a supported RMSE loss over 5% on any of the seven bands, fewer wins against holding in a band on all or excluded gauges, or worse mean or median paired percentage RMSE across all or excluded sites on full or week two. Do not tune on outcomes. Check joint effects separately before retention.

## Results

Delayed and instantaneous bank response improved the six local full-run scores. The ungrouped neutral partition alone changed concentrations and failed the broad comparison.

## Physics

Splitting a single incoming branch into multiple ports changes how the limiter identifies a lone donor.

## Prediction

A contaminated control prevents attribution of this gain.

## Decision

Reject the ungrouped result and repeat with related ports grouped at common nodes.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

Nearest-bank depth weighting remains provisional.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject the ungrouped result and repeat with related ports grouped at common nodes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-lanes-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-lanes-20261228.json)
