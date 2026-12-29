# Is bank flow distinguishable from an artificial numerical split?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-control-20261228.html) · Delta salinity · 2026-12-28 · completed

Grouping sibling ports recovered the neutral result and isolated a small left-bank signal.

## Question

Can we isolate local bank contrast from changes in the rest of the network?

## Method

First group sibling ports in the conservative limiter and repeat neutral, bend-memory and instantaneous tests for the same Emmaton sections. Separately translate the unsplit section value only by the bank minus bulk contrast of the simultaneous simulation. Require zero contrast on the neutral run and never change a channel mass through the observation operator.

## Measured

Use all emmaton-lanes criteria and confirm the neutral grouping recovers control within 0.00001 in conductivity. Require the same inputs, clocks and water, finite nonnegative tracer and a relative budget residual below one part per million. Score all 43 sites including the eight excluded gauges at matched quarter hours with at least 24 readings. Report RMSE, MAE and bias on the full run, weeks and shorter bands from the earlier study including day 14. Holding uses a reading within six hours of issue. Reject any change with a supported RMSE loss over 5% on any of the seven bands, fewer wins against holding in a band on all or excluded gauges, or worse mean or median paired percentage RMSE across all or excluded sites on full or week two. Do not tune on outcomes. Check joint effects separately before retention.

## Results

The neutral split matched within 0.00001 microsiemens per centimeter. Both fully coupled lane options still missed regional checks.

Changing only the Emmaton readout improved all six runs by roughly 0.1%. Median absolute M2 delay moved from 1.615 to 1.609 hours.

## Physics

A bank can experience a different salt signal than the whole section. The remaining discrepancy is much larger than the isolated contrast.

## Prediction

Both observation-only options passed the nominal tests.

## Decision

Retain the finite-response contrast for a paired diagnostic. Do not change the network solution.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

Unknown intake depth can dominate this small effect.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Retain the finite-response contrast for a paired diagnostic. Do not change the network solution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-control-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-control-20261228.json)
