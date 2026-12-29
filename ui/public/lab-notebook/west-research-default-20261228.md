# Do the three changes survive an independent restart and a wider scorecard?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/west-research-default-20261228.html) · Delta salinity · 2026-12-28 · completed

The independent research start reproduced all six runs exactly. Average paired error fell 1.19%, with the strongest gains in the western interior.

## Question

Does a reusable implementation without test patches give the same answer, protect the rest of the Delta and justify becoming the next local comparison?

## Method

Independently assemble the candidate from the earlier river starts, both parallel arms, the prior-tide pool balance, the corroborated pool correction and the physically mapped observation point. No access to the scored observations in the restart. Compare raw series against the three-change run. Recompute matching scores from stored output. Check sparse support, worse stations, bias and absolute errors, all seven bands, strength of gains and signs when dropping each start. Report the eight excluded gauges separately. Count threshold crossings relative to holding. Check earlier, pre-pool research results separately and run the related software regression checks. No extra sites or dates added to compensate for losses.

## Measured

All six must reproduce timestamps, physics and sample values to 1e-5 or better. Require earlier individual tests and joint checks, the original gates and no greater than 5% RMSE losses in ANY of the seven pooled or withheld lead bands at any supported gauge. No decrease in aggregate hold wins in any band. Check sign of mean paired percentage change omitting each date. Report reversals of direction and real residual limits. Test measurement support and missing origins. Promote only to an explicit research entry point. Keep issued forecasts, regular defaults and the reserve unchanged. Report root mean square error (RMSE), mean absolute error and bias at all 43 sites including eight withheld, exact matching every 15 minutes, minimum 24 readings per comparison, full, 0-48, 48-120, 120-240, 240-336, week two and day 14 hours. Preserve times, water, forcing and holdout, nonnegative tracer and relative budget below 1e-6. Block adoption on any full-run or week-two RMSE regression above 5% on a supported gauge, worsening median paired relative RMSE or loss of aggregate wins over holding on either all sites or the withheld group for whole and week two. Show adverse bands including the last day. No tuning to these results. Only local research promotion.

## Results

All six sets of 43 predictions matched exactly. Water and timestamps matched. All tracer values were nonnegative. The largest revised relative budget residual was below 0.000000045.

Of 233 supported station runs, 127 improved and 41 worsened. Forty improved more than 1% and one worsened more than 1%. The largest increase anywhere across seven lead bands was 4.81% at Rio Vista Bridge on days 6–10. Dropping any one start left a mean improvement between 0.95% and 1.32%.

Full-run wins over holding were 92 before the prior-tide update, 94 after it and 95 with the three changes. Day 14 went from 111 to 113 of 218. Across excluded sites, 38 of 48 full runs improved but the count of wins over holding stayed at 23.

All nine experiment checks and 696 broader software tests passed, including river, salt, tidal, forecast, fish and biology code.

## Physics

Only the initial salt estimates change transport. The gauge position is an observation change. Inputs and accounting were checked separately.

## Prediction

Median changes were small. The original five 336-hour windows and the 332-hour window are historical tests. No issued or DSM2 forecast win follows.

## Decision

Promote west_start.py as the local research comparison. Keep the operational setup unchanged.

## Limitations

Use Sturgeon 2.1.3 d4fb95ab plus the registered Franks Tract prior-tide trial. Freeze the cases, observations and historical controls from bay_franks_20261228/receipts.json and native-scores.json (local notebook e9bfa627). Use 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours, Nov 19 at 12 UTC for 332. No information after issue for starting corrections. Eight evaluation sites excluded from the corrections. Every start has been seen. Preserve the protected reserve. Historical forcing can include later reconstruction. Holding uses the latest reading in six hours before issue. No matched DSM2 conductivity prediction here. Report no forecast or production gain from replays.

One activation of the lagoon correction is insufficient for operational confidence. Software checks do not evaluate biological forecasts.

## Reproduction

Follow reproduce.md in tools/validation/bay_west_delta_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Promote west_start.py as the local research comparison. Keep the operational setup unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/west-research-default-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/west-research-default-20261228.json)
