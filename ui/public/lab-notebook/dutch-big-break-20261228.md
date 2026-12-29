# Does correcting both western routes fix Dutch Slough salt supply?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/dutch-big-break-20261228.html) · Delta salinity · 2026-12-28 · completed

Keeping both western routes in the pre-run estimate reduced Dutch Slough error on five dates and left August unchanged.

## Question

Does extending the existing pre-issue correction to the parallel flooded basin improve both the gauge and downstream predictions?

## Method

The delivery audit found channel 215 supplied 81 to 83 percent of water routed from junction 223 into 274. The original DSJ reach includes the narrow channel 275 but omits the two broad connected channels 215 and 260 between its same two ends. Include both in the DSJ reach, retaining the original innovation, exponential length, cell bounds and all other settings. Check wet connectivity. As a sensitivity substitute the two broad channels for the narrow reach, leaving 275 untouched and connected via 215 and 260. Do not carry a new correction beyond the existing branch limits. Keep normal tides and transport. Verify the inventory change and all other starts.

## Measured

Both-route candidate only. Require a majority of Dutch Slough full and week-two errors lower, and lower medians of paired RMSE change for each of Dutch, Bacon Island and Holland Cut for whole and week two. Require no deterioration of median Dutch MAE or absolute bias. Show sensitivity and station errors at Antioch and Jersey Point. Report root mean square error (RMSE), mean absolute error and bias at all 43 sites including eight withheld, exact matching every 15 minutes, minimum 24 readings per comparison, full, 0-48, 48-120, 120-240, 240-336, week two and day 14 hours. Preserve times, water, forcing and holdout, nonnegative tracer and relative budget below 1e-6. Block adoption on any full-run or week-two RMSE regression above 5% on a supported gauge, worsening median paired relative RMSE or loss of aggregate wins over holding on either all sites or the withheld group for whole and week two. Show adverse bands including the last day. No tuning to these results. Only local research promotion.

## Results

The median paired full-run error fell 7.69% and mean absolute error fell 9.37%. Five of six starts improved in week two. The August measurement failed the existing channel plausibility check.

Across the Delta, 103 supported full runs improved and 34 worsened. The largest full-run increase was 0.09% at Middle River at Tracy Boulevard. The largest week-two increase was 0.59% at False River.

Keeping both routes won 95 of 231 comparisons with holding. Replacing the narrow route in the correction achieved 94. Both had 23 of 48 wins across excluded sites.

## Physics

The same ends connect via 275 and via 215 and 260. The original correction covered only the former. All three reaches were already in the water solver.

## Prediction

The additional win came at Dutch Slough on November 19. The gauge still lost the other five comparisons against holding.

## Decision

Keep the original narrow channel and include the parallel path in the research restart. Carry both into the joint trial.

## Limitations

Use Sturgeon 2.1.3 d4fb95ab plus the registered Franks Tract prior-tide trial. Freeze the cases, observations and historical controls from bay_franks_20261228/receipts.json and native-scores.json (local notebook e9bfa627). Use 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours, Nov 19 at 12 UTC for 332. No information after issue for starting corrections. Eight evaluation sites excluded from the corrections. Every start has been seen. Preserve the protected reserve. Historical forcing can include later reconstruction. Holding uses the latest reading in six hours before issue. No matched DSM2 conductivity prediction here. Report no forecast or production gain from replays.

A common pre-run correction cannot prove that every part of a shallow flooded basin has the same salinity.

## Reproduction

Follow reproduce.md in tools/validation/bay_west_delta_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Keep the original narrow channel and include the parallel path in the research restart. Carry both into the joint trial.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/dutch-big-break-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/dutch-big-break-20261228.json)
