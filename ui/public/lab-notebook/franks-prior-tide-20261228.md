# Can the prior tide initialize water already inside Franks Tract?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/franks-prior-tide-20261228.html) · Delta salinity · 2026-12-28 · completed

Correcting the salt in one mixed store helped Bacon Island on every start, including August.

## Question

The gauge updates reach the False River and Dutch Slough channels at issue, while water they sent into the tract keeps its old salt. Does accounting for a tidal day of that stored water help?

## Method

Test only the 25 hours ending at issue. Replay the signed conductivity increment already made on each wet channel end by the two western gauges. Hold those tide-mean increments constant over this past interval, mix them at each node in proportion to actual incoming channel discharge and include zero-increment external inflows. Advect this difference through the seven openings and across the two parts with the same water budgets. Do not change historical discharge or observations. Book the retained tracer change exactly once in the initial inventory. Compare both a single mixed store and the mapped +1 m split, each with and without this initialization. Leave Bacon Island, Holland Cut and the other seven withheld gauges out of the update.

## Measured

Use all six now-known windows and all 43 stations. Compare each initialized model against its own western-gauge control. Also compare split with memory against the original single store with western starts. Require nonnegative concentrations, unchanged water, unchanged clocks and starts outside the pool, pre-issue mass accounting within 1e-9 of inventory, prior and forecast donor draws below available volume, network residual below 1e-6 and tract residual below 1e-7. Stop for an unsupported bank or boundary source. Report full, early, week-two and day-14 errors against the last reading. Require full-period RMSE and MAE and week-two RMSE gains at both targets on at least five starts including August, with no supported full-period station losing over 5% RMSE. Keep all other outcomes as diagnostics. No coefficient selection.

## Results

Using 25 hours of prior exchange reduced Bacon Island RMSE from 88.92 to 84.20 in August and 162.62 to 151.12 µS/cm on October 3. Its full RMSE, mean absolute error and week-two RMSE all improved on six of six starts.

Holland Cut met all three conditions five times. September full RMSE rose from 32.01 to 33.26. Both sites improved every week-two score. No supported whole-period gauge worsened more than 5% in the mixed-pool trial.

The combined split and correction missed the August week-two requirement at Bacon. Against the split alone it also raised Holland error 6.0% in September.

## Physics

The estimated effect of the western update is carried only by water still stored at issue. Water, clocks and post-issue inputs are unchanged. Every new starting increment is counted once.

## Prediction

The single-store case passed the local comparisons. Holding the last reading still won five of six at Bacon. No general forecast gain has been shown.

## Decision

Retain the single-store experiment and check it independently in the unmodified transport solver. Reject the combined change.

## Limitations

Use the preceding six input receipts and fixed regional FAL and DSJ rules with 18 or more represented hours. Test the sensitivity to this assumed prior history only. All six periods have now been seen. Mixed historical forcing, no external matched DSM2 conductivity predictions and no new holdout. No activation or operational forecasts.

Assumes 25 hours of constant channel-end differences before issue. The same periods were already seen. No activation.

## Reproduction

Follow reproduce.md in tools/validation/bay_franks_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Retain the single-store experiment and check it independently in the unmodified transport solver. Reject the combined change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/franks-prior-tide-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/franks-prior-tide-20261228.json)
