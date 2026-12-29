# Can we protect Tracy without discarding a real salt signal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-uncertain-start-20261228.html) · Delta salinity · 2026-12-28 · completed

A calibration allowance protected the backup correction at all seven forecast intervals under both 3% shifts.

## Question

A three percent low bias in the two starting gauges pushes a Tracy forecast over the loss limit. Can an uncertainty allowance or a persistence requirement prevent this?

## Method

First admit only the signed part of each 25-hour discrepancy exceeding the larger of 5 microsiemens per centimeter or three percent of the measured value. This is a scenario based on a field calibration check, not a stated accuracy for CDEC. Separately require the discrepancy to agree in direction across three 24-hour blocks at both meters. Use only the weakest consistent discrepancy and require 18 observed hours per block. In both cases retain the original conductivity checks, shortest-path tapers, conservative booking and rule that the primary pair takes precedence. Compare nominal and plus or minus three percent coherent shifts in the fallback readings. Inspect ten percent extremes separately.

## Measured

Require all salt-corridor criteria on nominal data, no worse mean whole error when any single start is omitted, and every broad veto intact for both three percent shifts. Require both targets to improve on at least two dates. For research prefer the simpler passing method when robust. A ten percent shift is a severe sensitivity check. Hold the current method if neither protects all supported pairs under small shifts. Require the same inputs, clocks and water, finite nonnegative tracer and a relative budget residual below one part per million. Score all 43 sites including the eight excluded gauges at matched quarter hours with at least 24 readings. Report RMSE, MAE and bias on the full run, weeks and shorter bands from the earlier study including day 14. Holding uses a reading within six hours of issue. Reject any change with a supported RMSE loss over 5% on any of the seven bands, fewer wins against holding in a band on all or excluded gauges, or worse mean or median paired percentage RMSE across all or excluded sites on full or week two. Do not tune on outcomes. Check joint effects separately before retention.

## Results

The allowance lowered mean paired full RMSE by 0.759% across 233 records and 0.883% at eight excluded stations. The median change across the entire network was zero. Of 91 changed pairs, 72 gained and 19 lost. Holding wins rose from 95 to 96 of 231.

Active median RMSE dropped 7.58% at Bacon Island and 6.05% at Middle River. Second-week gains were 2.21% and 1.93%. Omitting any single date retained a mean gain.

The 3% input shifts retained gains of 0.50% to 1.00%. The three-day consistency alternative failed under low bias. A severe 10% low shift still caused an 8.78% Tracy loss with the allowance.

## Physics

Only the shared discrepancy beyond a field check allowance enters the initial inventory. No missing reading is synthesized.

## Prediction

The preset margin passed. Of 91 changed forecasts, 65 wins and 17 losses remain identifiable even with arbitrary verifying shifts of up to 3%. Nine are unresolved.

## Decision

Retain research_start.initialize as the local research start for these Delta replays. Keep production unchanged. Reject the three-day alternative.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

Only three dates used this fallback. No independent dates or measured calibration error distributions were available.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Retain research_start.initialize as the local research start for these Delta replays. Keep production unchanged. Reject the three-day alternative.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-uncertain-start-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-uncertain-start-20261228.json)
