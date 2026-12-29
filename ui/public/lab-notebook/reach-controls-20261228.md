# Which river changes the tide and which moves the losses upstream?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/reach-controls-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The Threemile path caused the largest remote losses. Changing the Sacramento reach also failed.

## Question

Can the two physically separate path corrections stand alone?

## Method

Two independent ablations of tidal-axis-water. Rebuild the entire expanded water, warm state and salt with only the Threemile connection (309 and 310) or only the Sacramento main stem at Rio Vista (430 and 431). Compare with the unchanged baseline.

## Measured

Same hydraulic and salt vetoes as tidal-axis-water, applying the required target gains to the treated reach. Require the other northern gauge to be protected. Water changes by design. Require the same boundary inputs and clocks, finite nonnegative tracer and a relative budget residual below one part per million. Score all 43 sites including the eight excluded gauges at matched quarter hours with at least 24 readings. Report RMSE, MAE and bias on the full run, weeks and shorter bands from the earlier study including day 14. Holding uses a reading within six hours of issue. Reject any change with a supported RMSE loss over 5% on any of the seven bands, fewer wins against holding in a band on all or excluded gauges, or worse mean or median paired percentage RMSE across all or excluded sites on full or week two. Do not tune on outcomes. Check joint effects separately before retention.

## Results

The Threemile-only solution reduced local median conductivity RMSE by 15.85% but lost 40.24% at Bacon Island in September.

The main stem alone cut median Rio Vista error by 14.06% and mean regional error by 0.51%. A 12.97% full-run loss at Cache Slough in November vetoed it.

Median absolute reversal error at Rio Vista fell from 27.58 to 26.08 minutes with that main stem change.

## Physics

The isolated solves pin the large upstream change to one connection, without establishing that either effective length is correct.

## Prediction

Both alternatives missed the all-site safeguards.

## Decision

Reject both. Resolve storage near Cache Slough before revisiting the main stem.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

Each trial changes the full hydraulic solution.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject both. Resolve storage near Cache Slough before revisiting the main stem.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/reach-controls-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/reach-controls-20261228.json)
