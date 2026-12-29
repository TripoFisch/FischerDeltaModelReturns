# Does real salt at the start of a warmup remove the August deficit?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-wet-start-20261228.html) · Delta salinity · 2026-12-28 · completed

Realistic salt at the start of the warmup helped two August sites but made many other stations worse.

## Question

What happens if a network that otherwise starts at zero conductivity is initialized from measurements available before its first transport step?

## Method

Control is the original cold start followed by the same archived warmup, own water, issue-time starts and prior-tide adjustment. Use the preceding 25 hours through the first transport instant only, positive readings at given sites covering at least 18 different hours with recent and early support. Exclude all eight withheld sites. Place the means at their channel positions. Interpolate across connected channels and pools using a graph harmonic extension with conductance proportional to wet area divided by length. This is an initial field estimate. As sensitivity start every cell with the median of the same anchors. Re-run pre-issue transport and derive all issue corrections afresh. Where station history is inadequate or initialization already has salt, retain the control. No later readings used for interpolation.

## Measured

Require at least three gauges and account for every initial inventory and warm transfer. Target August 19 improvements in RMSE and MAE on both Bacon and Holland, also lower week-two RMSE and better median full-period relative error over withheld gauges. Check later starts for residual effects. Show the full-length sign of change against a uniform seed. Only the mapped arm is eligible. Report root mean square error (RMSE), mean absolute error and bias at all 43 sites including eight withheld, exact matching every 15 minutes, minimum 24 readings per comparison, full, 0-48, 48-120, 120-240, 240-336, week two and day 14 hours. Preserve times, water, forcing and holdout, nonnegative tracer and relative budget below 1e-6. Block adoption on any full-run or week-two RMSE regression above 5% on a supported gauge, worsening median paired relative RMSE or loss of aggregate wins over holding on either all sites or the withheld group for whole and week two. Show adverse bands including the last day. No tuning to these results. Only local research promotion.

## Results

August 19 error fell from 84.20 to 34.09 µS/cm at Bacon Island and from 106.41 to 23.70 at Holland Cut. September 3 error rose from 39.04 to 89.52 and from 33.26 to 68.57 respectively.

The connected estimate made 66 full runs and 70 week-two runs more than 5% worse. The withheld sites beat holding in 20 of 48 full runs, previously 23.

The uniform start also helped August Bacon and Holland, reaching 14.87 and 38.83. It beat holding in 98 of 231 across all gauges but exceeded the 5% loss limit 38 times and lost a withheld win.

## Physics

Initial inventory survives warmup. Real concentrations alone do not tell us how salt is distributed across an entire tidal network.

## Prediction

Both estimates failed the geographic safeguards. A larger number of wins over holding on the uniform arm hid serious individual losses.

## Decision

Reject both whole-network seeds. Test an observed, bounded storage adjustment where the deficit persists.

## Limitations

Use Sturgeon 2.1.3 d4fb95ab plus the registered Franks Tract prior-tide trial. Freeze the cases, observations and historical controls from bay_franks_20261228/receipts.json and native-scores.json (local notebook e9bfa627). Use 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours, Nov 19 at 12 UTC for 332. No information after issue for starting corrections. Eight evaluation sites excluded from the corrections. Every start has been seen. Preserve the protected reserve. Historical forcing can include later reconstruction. Holding uses the latest reading in six hours before issue. No matched DSM2 conductivity prediction here. Report no forecast or production gain from replays.

Five dates share the August 4 cold start. November 19 uses a different archive with eight supported initial gauges. Both seeds retain historical forcing.

## Reproduction

Follow reproduce.md in tools/validation/bay_west_delta_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject both whole-network seeds. Test an observed, bounded storage adjustment where the deficit persists.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-wet-start-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-wet-start-20261228.json)
