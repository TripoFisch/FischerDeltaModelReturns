# Can two independent waterways identify an error on a missing-gauge day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-corridor-20261228.html) · Delta salinity · 2026-12-28 · completed

Two working gauges recovered salt information when the normal pair could not be used.

## Question

Do Holland Cut and Victoria Canal contain useful information about initial salt at Bacon Island and Middle River when Highway 4 is unavailable?

## Method

When the paired restart did nothing, require both nearby records to pass the existing conductivity checks and agree in direction. Leave junction splits alone. Test two alternatives. First restore only Victoria Canal on its existing network. Separately spread only the smaller agreed discrepancy using the existing exponential tapers from both wet anchors, taking the stronger weight along connected rivers without doubling. Include Holland Cut and intervening connectors. Book the full initial inventory change.

## Measured

Require lower median full RMSE and MAE, week two RMSE and a majority of full wins at each focus on active starts. Reproduce all inactive forecasts. Require the same inputs, clocks and water, finite nonnegative tracer and a relative budget residual below one part per million. Score all 43 sites including the eight excluded gauges at matched quarter hours with at least 24 readings. Report RMSE, MAE and bias on the full run, weeks and shorter bands from the earlier study including day 14. Holding uses a reading within six hours of issue. Reject any change with a supported RMSE loss over 5% on any of the seven bands, fewer wins against holding in a band on all or excluded gauges, or worse mean or median paired percentage RMSE across all or excluded sites on full or week two. Do not tune on outcomes. Check joint effects separately before retention.

## Results

Holland Cut and Victoria Canal agreed on October 3, October 18 and November 2. Other starts reproduced control exactly. Active median RMSE fell 11.19% at Bacon Island and 9.73% at Middle River.

Across 233 supported pairs the mean change was −1.00%. Holding wins rose from 95 to 96 of 231. Using Victoria Canal alone lost 6.27% at Tracy on days 6 to 10.

## Physics

The shared discrepancy is applied once along connected water. Changes to initial inventory are booked. There is no invented Highway 4 value.

## Prediction

The two-gauge case passed nominal screens. Later sensitivity tests found a failure under low input bias.

## Decision

Reject the single-anchor update. Carry the two-gauge method into instrument stress tests before selecting an option.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

Only three development starts activated the fallback.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject the single-anchor update. Carry the two-gauge method into instrument stress tests before selecting an option.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-corridor-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-corridor-20261228.json)
