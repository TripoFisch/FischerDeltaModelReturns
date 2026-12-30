# Should a salt pulse shift gradually at launch or follow a separate station estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-clock-transition-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A second estimate of the coming tide caught the first-day Mallard miss. Introducing the shift gradually saved slightly more error over both weeks, but it still worsened the first day there.

## Question

Can we avoid an abrupt shift near launch and keep the timing gains over the following tides?

## Method

Keep the earlier continuous correction and wave and rate midpoint. Use the four delivery masks and the six historic starts. Test three independent changes to the midpoint difference before clipping, and a fourth control with a constant discount. No change to hydraulic or station forecasts, timing selection or data requirements.

First, introduce the midpoint change with a raised cosine starting at zero at issue and reaching one over the next double M2 period. Second, compare the earlier station projection with the hydraulic estimate over the first 100 predicted quarters. Both must come from the same scenario. Project the centered difference between station and hydraulic estimates onto the centered midpoint change before averaging the point estimates. Bound the fraction to the interval from zero to one. Third, let that fraction change with the local 100-quarter window across the forecast. For an unavailable station or zero correction energy use no timing change in projection methods. Compare to half the initial midpoint change throughout to isolate any effect of shrinking the change.

Check all earlier forecast controls exactly. Inspect both main horizons, first and final days, wins against holding and QUAL on the 21 and 15 matches, large losses relative to both controls and per-date joint improvements. For each method quantify the first 15-minute change from a measured launch reading when observed at nominal time. Recheck on a known periodic pulse and on conflicting, missing and flat estimates. Require lower paired mean RMSE and MAE at five days and overall under all masks, four or more dates improving on both, no large losses on those two windows or on day one, and no lost matched wins against holding or QUAL compared with the continuous control. Retain day-one average gains. Check the effect on agreement with the first measured state.

## Measured

Early and late error, maximum and mean launch step, health of first-day comparisons, matched competitor and station outcomes.

## Results

At Mallard on October 3, adding the entire timing change increased first-day error from 821.1 to 904.5 µS/cm. A gradual shift gave 861.5 and half strength 853.7. Both station checks retained 821.1. The moving check lowered average first-day error across the 210 records from 254.42 to 248.80.

Over five days the control, unguarded midpoint, gradual change, fixed station check, moving check and half change scored 283.20, 279.21, 279.56, 280.04, 279.85 and 280.66. Over both weeks the corresponding errors were 309.12, 307.16, 307.25, 307.49, 307.37 and 307.95. The moving test gave up 0.21 overall compared with the original midpoint.

The moving agreement check lowered five-day and full-window RMSE and MAE under all four reporting conditions. With six hours missing, the five-day error fell from 279.32 to 276.74 and overall from 307.98 to 306.76. No trial lost an earlier win over holding or QUAL on either main horizon. All four treatments avoided first-day regressions above 5% against the original continuous control.

The first predicted quarter differed from 214 nominal launch readings by 149.34 µS/cm on average before shifting, 154.45 after a full shift and 148.80 using the station checks. The largest step rose from 2,125 to 2,933 with the full shift. Both station checks kept the earlier maximum.

The moving check retained 17 of 21 wins over QUAL after five days with a mean advantage of 339.1 µS/cm, and 19 of 21 across both weeks with an advantage of 282.7. It still had 42 five-day losses against the unguarded midpoint, including one above 5%.

## Physics

A gradual change limits abrupt displacement of the moving salt front near launch. The separate local estimate can indicate when moving a pulse would increase disagreement. Its history overlaps the observations used in the hydraulic correction.

## Prediction

The safeguards passed on the reused dates. Station agreement reduces first-day risk, while gradual adjustment preserved more of the full-window improvement. Neither demonstrates performance on unseen hydraulic conditions.

## Decision

Keep the moving check and gradual transition as offline candidates. The opening-only and half corrections offer no compelling overall advantage. Test transfer and early uncertainty before any operational adoption.

## Limitations

The forecast of the station is available in this replay from prelaunch data. It shares that history with the hydraulic adjustment. It is not an independent sensor. A smaller first step can still be less accurate.

## Reproduction

Use the locked latency arrays and the included commands. All 45 combined checks passed. Both runs reproduced the 24 prediction locks and every score.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Checked repeated score tables and individual prior wins. These are estimates at gauges with no changes to channel mass or solver outputs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-clock-transition-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-clock-transition-20261230.json)
